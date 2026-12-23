# OpenRA Bot

A Rust bot for the opening of an **offline Allied skirmish** in [OpenRA Red Alert](https://www.openra.net/). It deploys the MCV, places seven buildings in the original order, and queues five light tanks. It watches the game window using PNG template matching and sends normal Windows mouse and keyboard input. It does not read game memory or change game files.

```mermaid
flowchart TD
    A[Load PNG templates] --> B[Press T in the offline skirmish]
    B --> C[Capture the game client and match templates]
    C --> D{Match found and game still focused?}
    D -->|Yes| E[Deploy, build, place or queue]
    E -->|More steps| C
    E -->|Opening complete| F[Exit]
    D -->|No| G[Stop with an error]
```

## Run on Windows

1. Install Rust 1.88 or later and clone this repo. In the repo directory, run `cargo build --release --locked`.
2. Start an **offline** Red Alert skirmish as the Allies on a grassy map. Use windowed or borderless mode, leave the game window unobstructed, and centre the camera on the MCV with room to build. The script assumes the default construction-tab shortcut, `Q`.
3. Run `cargo run --release --locked -- run --offline-skirmish`. Switch to the game and press and release `T`. Press `Esc` or switch away to stop. The bot runs once and exits when it has sent the queue clicks.

The build order is power plant, barracks, ore refinery, war factory, second power plant, second ore refinery, then service depot. The bot uses fixed placement offsets around the detected construction yard and timed waits from the original script. It can check that each click lands in the game client, but it cannot tell whether terrain is buildable, a structure was accepted, or the game queued every unit. Check those in-game. If construction is not ready before the next click, increase `--delay-scale` (for example, `--delay-scale 2`). `--spacing` changes the building offsets in pixels.

## Calibrate templates

The bundled crops are from one game setup. If the bot cannot find an image, recapture the named PNG from your own game window at the resolution, UI scale, and zoom you will play at. Use `--templates <folder>` to keep your crops separate. Each step needs at least one PNG from its group; see `Target::templates` in [`build_order.rs`](build_order.rs) for the filenames. Prefer a tight crop with visible contrast, and only lower `--confidence` after testing a saved screenshot.

```sh
cargo run --release --locked -- plan
cargo run --release --locked -- match screenshot.png mcv.png
```

`plan` and `match` work without Windows or a running game. `match` reports the centre and score of a match; it never sends input. The matcher compares greyscale patterns and does not rescale them. An entirely black capture typically means the display mode is not working with the screen capture; try windowed mode. If the game has a different window title, pass its exact title with `--window-title`.

## Code and checks

- `build_order.rs` defines the steps and placement offsets. The tests use simulated screen and input events.
- `vision.rs` handles PNG loading and template matching. It uses a sample pass to screen candidates and then checks the full crop.
- `windows.rs` captures the visible client and handles input. It stops when the game loses focus, moves or resizes, a target cannot be found, or you press `Esc`.
- `cargo test --locked` runs the build-order, matcher, and CLI tests without running the game.

The old Python experiments are historical and are not used by Cargo. Live use is Windows-only. Multiplayer is out of scope; `--offline-skirmish` is an explicit acknowledgement, not network-mode detection.
