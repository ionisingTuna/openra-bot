"""Run or check the current Allied Red Alert opener on Linux/X11."""

import argparse
from pathlib import Path
from time import monotonic, sleep

import cv2

from bot import BUILD_ORDER

MCV = ('mcv.png', 'mcv_grass.png', 'mcv_grass2.png')
YARD = tuple(f'deployed_mcv_grass_{n}.png' for n in range(1, 5))
VEHICLES = ('tank_context_menu.png', 'tank_context_menu_2.png')
TANK = ('light_tank_menu_1.png', 'light_tank_menu_2.png')
GROUPS = (MCV, YARD, VEHICLES, TANK, *(b.templates for b in BUILD_ORDER))
READY = tuple(tuple(f'ready-{name}' for name in b.templates) for b in BUILD_ORDER)


def load_profile(folder):
    profile = {}
    for group in dict.fromkeys((*GROUPS, *READY)):
        crops = []
        for name in group:
            path = folder / name
            if not path.is_file():
                continue
            crop = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
            if (crop is None or any(not 2 <= side <= 512 for side in crop.shape)
                    or crop.min() == crop.max()):
                raise ValueError(f'Invalid or flat template: {path}')
            crops.append(crop)
        if not crops:
            raise ValueError(f'Missing profile crop: {" / ".join(group)}')
        profile[group] = crops
    return profile


def match(frame, crops, confidence, around=None):
    x0, y0 = 0, 0
    if around is not None:
        x, y = around
        x0, y0 = max(0, x - 48), max(0, y - 32)
        frame = frame[y0:y + 32, x0:x + 48]
    best = None
    for crop in crops:
        h, w = crop.shape
        if h > frame.shape[0] or w > frame.shape[1]:
            continue
        _, score, _, (x, y) = cv2.minMaxLoc(cv2.matchTemplate(frame, crop, cv2.TM_CCOEFF_NORMED))
        point = x0 + x + w // 2, y0 + y + h // 2
        if around is not None and (abs(point[0] - around[0]) > 30 or abs(point[1] - around[1]) > 22):
            continue
        if score >= confidence and (best is None or score > best[1]):
            best = point, score
    return best


def slots(yard, size, sidebar, spacing):
    x, y = yard
    w, h = size
    directions = ((-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1))
    out = []
    for distance in (spacing, spacing * 4 // 3, spacing * 5 // 3, spacing * 2 // 3, spacing * 2, spacing * 7 // 3):
        for dx, dy in directions:
            p = (x + dx * distance, y + dy * distance)
            if 16 <= p[0] < min(w - 16, sidebar) and 16 <= p[1] < h - 16 and p not in out:
                out.append(p)
    return out


class X11Game:
    def __init__(self, title):
        from Xlib import X, XK, display
        from Xlib.ext import xtest
        from PIL import ImageGrab
        import numpy

        self.x, self.keys, self.input = X, XK, xtest
        self.grab, self.arrays = ImageGrab.grab, numpy
        self.display = display.Display()
        if not self.display.has_extension('XTEST'):
            raise ValueError('The X11 server does not support XTEST.')
        self.root = self.display.screen().root
        self.escape, self.arm = self.code('Escape'), self.code('F8')
        print(f'Focus {title} and press and release F8. Escape cancels.', flush=True)
        until = monotonic() + 120
        while monotonic() < until:
            focused = self.display.get_input_focus().focus
            if self.down(self.escape):
                raise ValueError('Stopped by Escape.')
            if hasattr(focused, 'get_wm_name') and self.down(self.arm) and focused.get_wm_name() == title:
                self.window = focused
                self.bounds = self.geometry()
                while self.down(self.arm):
                    self.guard()
                    if monotonic() >= until:
                        raise ValueError('F8 was not released.')
                    sleep(0.04)
                self.guard()
                return
            sleep(0.04)
        raise ValueError('Timed out waiting for F8 in the focused OpenRA window.')

    def code(self, key):
        code = self.display.keysym_to_keycode(self.keys.string_to_keysym(key))
        if not code:
            raise ValueError(f'X11 key is not mapped: {key}')
        return code

    def down(self, key):
        return bool(self.display.query_keymap()[key // 8] & (1 << (key % 8)))

    def geometry(self):
        g = self.window.get_geometry()
        pos = self.root.translate_coords(self.window, 0, 0)
        screen = self.root.get_geometry()
        if (not pos.same_screen or not 0 <= pos.x <= screen.width - g.width
                or not 0 <= pos.y <= screen.height - g.height or g.width * g.height > 16_777_216
                or min(g.width, g.height) < 240):
            raise ValueError('OpenRA must fit entirely on one X11 desktop.')
        return pos.x, pos.y, g.width, g.height

    def guard(self):
        if self.down(self.escape):
            raise ValueError('Stopped by Escape.')
        if self.display.get_input_focus().focus != self.window:
            raise ValueError('OpenRA lost focus; stopped.')
        if self.window.get_attributes().map_state != self.x.IsViewable or self.geometry() != self.bounds:
            raise ValueError('OpenRA stopped being visible, moved or resized; stopped.')

    def frame(self):
        self.guard()
        x, y, w, h = self.bounds
        rgb = self.grab(bbox=(x, y, x + w, y + h), xdisplay=self.display.get_display_name())
        self.guard()
        return cv2.cvtColor(self.arrays.asarray(rgb), cv2.COLOR_RGB2GRAY)

    def wait(self, duration):
        until = monotonic() + duration
        while monotonic() < until:
            self.guard()
            sleep(min(0.035, max(0, until - monotonic())))

    def click(self, point):
        x, y, w, h = self.bounds
        px, py = point
        if not 0 <= px < w or not 0 <= py < h:
            raise ValueError('Refused click outside the OpenRA window.')
        self.guard()
        self.input.fake_input(self.display, self.x.MotionNotify, root=self.root, x=x + px, y=y + py)
        self.display.sync()
        self.guard()
        # Another window could cover the focused game without taking focus.
        if self.root.query_pointer().child != self.window:
            child = self.root.query_pointer().child
            current = self.window
            while hasattr(current, 'query_tree') and current != self.root and current != child:
                current = current.query_tree().parent
            if current != child or current == self.root:
                raise ValueError('Another window covers the click location; stopped.')
            pointer = self.window.query_pointer()
            if not (0 <= pointer.win_x < w and 0 <= pointer.win_y < h):
                raise ValueError('Pointer is not over the OpenRA window; stopped.')
        self.guard()
        self.input.fake_input(self.display, self.x.ButtonPress, detail=1)
        self.input.fake_input(self.display, self.x.ButtonRelease, detail=1)
        self.display.sync()
        self.wait(0.12)

    def key(self, key):
        self.guard()
        code = self.code(key)
        self.input.fake_input(self.display, self.x.KeyPress, detail=code)
        self.input.fake_input(self.display, self.x.KeyRelease, detail=code)
        self.display.sync()
        self.wait(0.28)


def run(game, profile, confidence, spacing, delay_scale):
    def find(group, timeout=4, around=None):
        limit = monotonic() + timeout
        threshold = max(0.91, confidence) if around is not None else confidence
        while True:
            hit = match(game.frame(), profile[group], threshold, around)
            if hit is not None:
                return hit[0]
            if monotonic() >= limit:
                return None
            game.wait(0.14)

    def require(group):
        point = find(group)
        if point is None:
            raise ValueError(f'Cannot find {group[0]}; check the profile and camera.')
        return point

    w, h = game.bounds[2:]
    mcv = require(MCV)
    if not spacing <= mcv[0] < w - spacing or not spacing <= mcv[1] < h - spacing:
        raise ValueError('Centre the camera on the MCV and restart.')
    game.click(mcv)
    game.key('f')
    yard = find(YARD, 10)
    if yard is None:
        raise ValueError('Could not confirm MCV deployment; stopped.')
    game.key('e')
    locations = slots(yard, (w, h), require(BUILD_ORDER[0].templates)[0] - 90, spacing)
    if len(locations) < len(BUILD_ORDER):
        raise ValueError('Not enough space in the visible playfield.')
    used = set()
    for step, (building, ready) in enumerate(zip(BUILD_ORDER, READY), 1):
        print(f'{step}/8 Build {building.name}', flush=True)
        game.key('e')
        icon = require(building.templates)
        game.click(icon)
        mark = find(ready, 10 + building.delay * 3 * delay_scale, icon)
        if mark is None:
            raise ValueError(f'{building.name} never showed READY; no placement attempted.')
        game.click(mark)
        for point in [p for p in locations if p not in used][:35]:
            game.click(point)
            game.wait(0.48)
            game.key('e')
            if find(ready, 0.85, icon) is not None:
                continue
            normal = require(building.templates)
            if abs(normal[0] - icon[0]) > 25 or abs(normal[1] - icon[1]) > 22:
                raise ValueError(f'{building.name} moved in the sidebar; cannot confirm placement.')
            used.add(point)
            break
        else:
            raise ValueError(f'OpenRA rejected placement for {building.name}; check terrain or spacing.')
    game.click(require(VEHICLES))
    tank = require(TANK)
    for _ in range(5):
        game.click(tank)
    print('8/8 Queued five light tanks. Check the vehicle queue in OpenRA.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('check', 'run'))
    parser.add_argument('--templates', type=Path, required=True, help='Folder with normal and READY crops.')
    parser.add_argument('--image', type=Path, help='Saved screenshot of an undeployed MCV, for check.')
    parser.add_argument('--offline-skirmish', action='store_true', help='Acknowledge input runs are offline only.')
    parser.add_argument('--window-title', default='OpenRA - Red Alert')
    parser.add_argument('--spacing', type=int, default=72)
    parser.add_argument('--confidence', type=float, default=0.85)
    parser.add_argument('--delay-scale', type=float, default=1.0)
    args = parser.parse_args()
    if not (20 <= args.spacing <= 1000 and 0.70 <= args.confidence <= 1.0 and 0.5 <= args.delay_scale <= 10.0):
        parser.error('Spacing must be 20 to 1000, confidence 0.70 to 1.0, and delay scale 0.5 to 10.')
    if args.mode == 'run' and (not args.offline_skirmish or args.image is not None):
        parser.error('Run requires --offline-skirmish and does not accept --image.')
    if args.mode == 'check' and args.image is None:
        parser.error('Check requires --image.')
    try:
        profile = load_profile(args.templates.expanduser())
        if args.mode == 'run':
            run(X11Game(args.window_title), profile, args.confidence, args.spacing, args.delay_scale)
        else:
            frame = cv2.imread(str(args.image.expanduser()), cv2.IMREAD_GRAYSCALE)
            if frame is None:
                raise ValueError(f'Cannot read screenshot: {args.image}')
            hit = match(frame, profile[MCV], args.confidence)
            if hit is None:
                raise ValueError('No MCV match. Check the screenshot scale and update your crops.')
            print(f'MCV match at {hit[0]}, score {hit[1]:.3f}. No input sent.')
    except (ImportError, OSError, ValueError) as exc:
        parser.exit(1, f'OpenRA: {exc}\n')
    except KeyboardInterrupt:
        parser.exit(130, 'Stopped.\n')


if __name__ == '__main__':
    main()
