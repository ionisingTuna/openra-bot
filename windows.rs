use crate::{
    Settings,
    build_order::{self, Button, Desktop, Point, Result, Size, Target},
    vision::{self, CAPTURE_INTERVAL, Hit, Template},
};
use image::GrayImage;
use std::{
    collections::HashMap,
    io, mem,
    ptr::null_mut,
    slice, thread,
    time::{Duration, Instant},
};
use windows_sys::Win32::{
    Foundation::{HWND, POINT, RECT},
    Graphics::Gdi::{
        BI_RGB, BITMAPINFO, BITMAPINFOHEADER, BitBlt, ClientToScreen, CreateCompatibleDC,
        CreateDIBSection, DIB_RGB_COLORS, DeleteDC, DeleteObject, GdiFlush, GetDC, ReleaseDC,
        SRCCOPY, SelectObject,
    },
    UI::{
        HiDpi::{DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2, SetProcessDpiAwarenessContext},
        Input::KeyboardAndMouse::{
            GetAsyncKeyState, INPUT, INPUT_0, INPUT_KEYBOARD, INPUT_MOUSE, KEYBDINPUT,
            KEYEVENTF_KEYUP, KEYEVENTF_SCANCODE, MAPVK_VK_TO_VSC, MOUSEEVENTF_LEFTDOWN,
            MOUSEEVENTF_LEFTUP, MOUSEEVENTF_RIGHTDOWN, MOUSEEVENTF_RIGHTUP, MOUSEINPUT,
            MapVirtualKeyW, SendInput, VK_ESCAPE,
        },
        WindowsAndMessaging::{
            GA_ROOT, GetAncestor, GetClientRect, GetForegroundWindow, GetSystemMetrics,
            GetWindowTextW, GetWindowThreadProcessId, IsIconic, SM_CXVIRTUALSCREEN,
            SM_CYVIRTUALSCREEN, SM_XVIRTUALSCREEN, SM_YVIRTUALSCREEN, SetCursorPos,
            WindowFromPoint,
        },
    },
};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
struct Geometry {
    origin: Point,
    size: Size,
}

struct Game {
    hwnd: HWND,
    pid: u32,
    bounds: Geometry,
    templates: HashMap<Target, Vec<Template>>,
    confidence: f64,
}

fn os_error(context: &str) -> String {
    format!("{context}: {}", io::Error::last_os_error())
}

fn key_down(vk: u16) -> bool {
    // SAFETY: GetAsyncKeyState takes a virtual-key code and no borrowed memory.
    unsafe { GetAsyncKeyState(i32::from(vk)) < 0 }
}

fn title(hwnd: HWND) -> String {
    let mut buffer = [0_u16; 256];
    // SAFETY: buffer is writable for its given length. A missing title returns 0.
    let n = unsafe { GetWindowTextW(hwnd, buffer.as_mut_ptr(), buffer.len() as i32) };
    String::from_utf16_lossy(&buffer[..n.max(0) as usize])
}

fn window_pid(hwnd: HWND) -> u32 {
    let mut pid = 0;
    // SAFETY: pid points to a writable u32 for the full call.
    unsafe { GetWindowThreadProcessId(hwnd, &mut pid) };
    pid
}

fn geometry(hwnd: HWND) -> Result<Geometry> {
    let mut rect = RECT::default();
    let mut origin = POINT::default();
    // SAFETY: rect and origin are valid mutable Win32 structures.
    unsafe {
        if hwnd.is_null()
            || GetClientRect(hwnd, &mut rect) == 0
            || ClientToScreen(hwnd, &mut origin) == 0
        {
            return Err(os_error("can't read game window bounds"));
        }
        let size = Size(rect.right - rect.left, rect.bottom - rect.top);
        let left = GetSystemMetrics(SM_XVIRTUALSCREEN);
        let top = GetSystemMetrics(SM_YVIRTUALSCREEN);
        let right = left + GetSystemMetrics(SM_CXVIRTUALSCREEN);
        let bottom = top + GetSystemMetrics(SM_CYVIRTUALSCREEN);
        if !(320..=8192).contains(&size.0)
            || !(240..=8192).contains(&size.1)
            || i64::from(size.0) * i64::from(size.1) > 16_777_216
            || origin.x < left
            || origin.y < top
            || origin.x + size.0 > right
            || origin.y + size.1 > bottom
        {
            return Err("game client must be fully visible, between 320x240 and 8192x8192, and no more than 16 MP".into());
        }
        Ok(Geometry {
            origin: Point(origin.x, origin.y),
            size,
        })
    }
}

fn capture(g: Geometry) -> Result<GrayImage> {
    let Geometry {
        origin: Point(x, y),
        size: Size(w, h),
    } = g;
    // SAFETY: dimensions were validated; we own the screen DC, memory DC and
    // 32-bit top-down DIB until cleanup. The DIB buffer is read only after GdiFlush.
    unsafe {
        let root = GetDC(null_mut());
        if root.is_null() {
            return Err(os_error("screen DC unavailable"));
        }
        let mem_dc = CreateCompatibleDC(root);
        if mem_dc.is_null() {
            let e = os_error("capture DC unavailable");
            ReleaseDC(null_mut(), root);
            return Err(e);
        }
        let info = BITMAPINFO {
            bmiHeader: BITMAPINFOHEADER {
                biSize: mem::size_of::<BITMAPINFOHEADER>() as u32,
                biWidth: w,
                biHeight: -h,
                biPlanes: 1,
                biBitCount: 32,
                biCompression: BI_RGB,
                ..Default::default()
            },
            ..Default::default()
        };
        let mut bits = null_mut();
        let bitmap = CreateDIBSection(root, &info, DIB_RGB_COLORS, &mut bits, null_mut(), 0);
        let result = if bitmap.is_null() || bits.is_null() {
            Err(os_error("capture bitmap unavailable"))
        } else {
            let previous = SelectObject(mem_dc, bitmap);
            if previous.is_null() || previous as isize == -1 {
                Err(os_error("can't select capture bitmap"))
            } else {
                let result = if BitBlt(mem_dc, 0, 0, w, h, root, x, y, SRCCOPY) == 0
                    || GdiFlush() == 0
                {
                    Err(os_error("screen capture failed"))
                } else {
                    let raw = slice::from_raw_parts(bits.cast::<u8>(), w as usize * h as usize * 4);
                    let gray = raw
                        .as_chunks::<4>()
                        .0
                        .iter()
                        .map(|p| {
                            ((29 * u32::from(p[0])
                                + 150 * u32::from(p[1])
                                + 77 * u32::from(p[2])
                                + 128)
                                >> 8) as u8
                        })
                        .collect();
                    GrayImage::from_raw(w as u32, h as u32, gray)
                        .ok_or_else(|| "invalid screen buffer".into())
                };
                SelectObject(mem_dc, previous);
                result
            }
        };
        DeleteDC(mem_dc);
        if !bitmap.is_null() {
            DeleteObject(bitmap);
        }
        ReleaseDC(null_mut(), root);
        result
    }
}

fn mouse(flags: u32) -> INPUT {
    INPUT {
        r#type: INPUT_MOUSE,
        Anonymous: INPUT_0 {
            mi: MOUSEINPUT {
                dwFlags: flags,
                ..Default::default()
            },
        },
    }
}

fn keyboard(scan: u16, flags: u32) -> INPUT {
    INPUT {
        r#type: INPUT_KEYBOARD,
        Anonymous: INPUT_0 {
            ki: KEYBDINPUT {
                wScan: scan,
                dwFlags: flags,
                ..Default::default()
            },
        },
    }
}

fn send(events: [INPUT; 2]) -> Result<()> {
    // SAFETY: canonical down/up pair with matching event layouts and array length.
    let n = unsafe { SendInput(2, events.as_ptr(), mem::size_of::<INPUT>() as i32) };
    if n == 2 {
        return Ok(());
    }
    let e = os_error("Windows rejected input (use the same privilege level as the game)");
    if n == 1 {
        // One down event entered the queue. Release it to avoid a stuck key/button.
        unsafe { SendInput(1, &events[1], mem::size_of::<INPUT>() as i32) };
    }
    Err(e)
}

impl Game {
    fn guard(&self) -> Result<()> {
        if key_down(VK_ESCAPE) {
            return Err("stopped by Escape".into());
        }
        // SAFETY: these only inspect the foreground window and stored handle.
        if unsafe { GetForegroundWindow() } != self.hwnd
            || window_pid(self.hwnd) != self.pid
            || unsafe { IsIconic(self.hwnd) } != 0
        {
            return Err("game lost focus; stopped without trying to refocus it".into());
        }
        if geometry(self.hwnd)? != self.bounds {
            return Err("game window moved or resized; stopped".into());
        }
        Ok(())
    }
}

impl Desktop for Game {
    fn find(&mut self, target: Target, timeout: Duration) -> Result<Point> {
        let until = Instant::now() + timeout;
        loop {
            self.guard()?;
            let screen = capture(self.bounds)?;
            self.guard()?;
            let mut best: Option<Hit> = None;
            for template in &self.templates[&target] {
                if let Some(hit) = template.locate(&screen, self.confidence, || {
                    if key_down(VK_ESCAPE) || unsafe { GetForegroundWindow() } != self.hwnd {
                        self.guard()?;
                    }
                    Ok(())
                })? && best.is_none_or(|old| hit.score > old.score)
                {
                    best = Some(hit);
                    if hit.score >= 1.0 {
                        break;
                    }
                }
            }
            self.guard()?;
            if let Some(hit) = best {
                return Ok(hit.point);
            }
            let remaining = until.saturating_duration_since(Instant::now());
            if remaining.is_zero() {
                return Err(format!(
                    "cannot find {} at confidence {:.2}; check game scale and templates",
                    target.label(),
                    self.confidence
                ));
            }
            self.wait(remaining.min(CAPTURE_INTERVAL))?;
        }
    }

    fn click(&mut self, local: Point, button: Button) -> Result<()> {
        self.guard()?;
        if !self.bounds.size.contains(local) {
            return Err("refusing to click outside game client".into());
        }
        let screen = POINT {
            x: local.0 + self.bounds.origin.0,
            y: local.1 + self.bounds.origin.1,
        };
        // SAFETY: point is inside the game bounds and window handles aren't dereferenced.
        if unsafe { GetAncestor(WindowFromPoint(screen), GA_ROOT) } != self.hwnd {
            return Err("game target is covered by another window; stopped".into());
        }
        if unsafe { SetCursorPos(screen.x, screen.y) } == 0 {
            return Err(os_error("can't move cursor"));
        }
        self.guard()?;
        let (down, up) = match button {
            Button::Left => (MOUSEEVENTF_LEFTDOWN, MOUSEEVENTF_LEFTUP),
            Button::Right => (MOUSEEVENTF_RIGHTDOWN, MOUSEEVENTF_RIGHTUP),
        };
        send([mouse(down), mouse(up)])?;
        self.wait(Duration::from_millis(90))
    }

    fn buildings_tab(&mut self) -> Result<()> {
        self.guard()?;
        // SAFETY: this maps one virtual-key code and takes no pointers.
        let scan = unsafe { MapVirtualKeyW(u32::from(b'Q'), MAPVK_VK_TO_VSC) } as u16;
        if scan == 0 {
            return Err("can't map Q key for buildings tab".into());
        }
        send([
            keyboard(scan, KEYEVENTF_SCANCODE),
            keyboard(scan, KEYEVENTF_SCANCODE | KEYEVENTF_KEYUP),
        ])
    }

    fn wait(&mut self, duration: Duration) -> Result<()> {
        let until = Instant::now() + duration;
        loop {
            self.guard()?;
            let remaining = until.saturating_duration_since(Instant::now());
            if remaining.is_zero() {
                return Ok(());
            }
            thread::sleep(remaining.min(Duration::from_millis(25)));
        }
    }

    fn size(&self) -> Size {
        self.bounds.size
    }
}

pub fn run(config: Settings) -> Result<()> {
    // SAFETY: called before any window geometry or capture, using a documented context constant.
    if unsafe { SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2) } == 0 {
        return Err(os_error("can't enable physical-pixel capture"));
    }
    let mut templates = HashMap::new();
    for target in Target::ALL {
        let mut variants = Vec::new();
        for name in target.templates() {
            let path = config.templates.join(name);
            if !path
                .try_exists()
                .map_err(|e| format!("{}: {e}", path.display()))?
            {
                continue;
            }
            let template = Template::new(vision::read_png(&path)?)
                .map_err(|e| format!("{}: {e}", path.display()))?;
            variants.push(template);
        }
        if variants.is_empty() {
            return Err(format!(
                "no {} template found in {} (expected one of: {})",
                target.label(),
                config.templates.display(),
                target.templates().join(", ")
            ));
        }
        templates.insert(target, variants);
    }
    const T: u16 = b'T' as u16;
    let acceptable = |title: &str| match &config.title {
        Some(expected) => title == expected,
        None => matches!(title, "OpenRA - Red Alert" | "Red Alert" | "OpenRA"),
    };
    println!("Switch to the offline Allied skirmish and press and release T. Esc cancels.");
    let mut previous = key_down(T);
    let hwnd = loop {
        if key_down(VK_ESCAPE) {
            return Err("stopped by Escape".into());
        }
        let active = key_down(T);
        if active && !previous {
            // SAFETY: only returns the current foreground window handle.
            let hwnd = unsafe { GetForegroundWindow() };
            if !hwnd.is_null() && acceptable(&title(hwnd)) {
                break hwnd;
            }
            eprintln!("T ignored: activate the OpenRA Red Alert window and try again");
        }
        previous = active;
        thread::sleep(Duration::from_millis(20));
    };
    let pid = window_pid(hwnd);
    if pid == 0 {
        return Err("game window closed".into());
    }
    let mut game = Game {
        hwnd,
        pid,
        bounds: geometry(hwnd)?,
        templates,
        confidence: config.confidence,
    };
    while key_down(T) {
        game.wait(Duration::from_millis(20))?;
    }
    build_order::run(&mut game, config.spacing, config.delay_scale)?;
    println!("Opening actions sent. Check the placement and light tank queue in-game.");
    Ok(())
}
