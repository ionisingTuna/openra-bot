# openra-bot

A build-order bot for [OpenRA](https://www.openra.net/) (the open source
Command & Conquer: Red Alert engine). It plays the opening of a skirmish
match hands-free: it watches the screen with OpenCV template matching and
sends mouse and keyboard input to the local game window.

The current Python path is tested on Linux/X11 against OpenRA Red Alert
release-20250330. The original Windows script remains available as a legacy
experiment.
## Screenshots

Synthetic examples with fictional data.

![Synthetic opening base layout with buildings around the construction yard](screenshots/base-layout.png)

![Synthetic opening build order checklist for an offline skirmish](screenshots/build-order.png)

## Run the offline skirmish opener (Linux/X11)

Use Python 3.10+ and [OpenRA Red Alert](https://www.openra.net/) release-20250330.
The tested profile is in the separate [OpenRA Bot Rust repository](https://github.com/ionisingTuna/openra-bot-rust).
Only its `reference-profile/` PNGs are needed, not Rust or a Rust build. Clone
both repositories alongside each other, then from this Python repository run:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-x11.txt
python skirmish.py run --templates ../openra-bot-rust/reference-profile --offline-skirmish
```

Use Red Alert in English at 1280 × 720 windowed, UI scale 1, default zoom, and
default `F` (deploy) and `E` (buildings) shortcuts. Start a fresh offline Allied
skirmish on open grass with ample cash and centre on the starting MCV (`Q`
then `Home` if needed). With the game focused, press and release `F8`. The bot
never refocuses the game; hold `Esc` briefly or switch to another window to stop.

It deploys the MCV, places a power plant, barracks, refinery, war factory, second
power plant, second refinery and service depot, then queues five light tanks.
It waits for `READY` and retries a placement if the game rejects it. It stops
instead of guessing when a required target or confirmation is missing. A failed
run may leave a partly built base; restart the skirmish or continue manually.
The full sequence was tested using the reference crops in an offline local test
with fast production and $20,000 starting cash.

Before arming the bot, take an unscaled PNG of the game client with the
undeployed MCV visible and run this no-input check:

```sh
python skirmish.py check --templates ../openra-bot-rust/reference-profile --image start.png
```

A match confirms the starting MCV crop, not all later screens. If your setup
looks different, follow the Rust repo's `reference-profile/README.md` to capture
replacement normal and `READY` PNGs. Centre the camera and use open terrain if
placement stalls. `--delay-scale 2` gives buildings more time to finish;
`--spacing 96` changes the initial ring of candidate placements.

## Legacy Windows experiment

`python bot.py` still uses the older templates, Windows PyAutoGUI/pydirectinput
and keyboard hotkey `t`. Install `requirements.txt` for this path. It has fixed
waits and placements and is **not** verified on the current release. Use an
offline skirmish only.

## Tests and CI

The tests and strict type checks run on Python 3.10 in GitHub Actions for
pull requests and pushes to `main`. They use a fake desktop, so OpenRA,
Windows GUI libraries, screen capture and real mouse/keyboard input are
not needed. The legacy screen experiments are not part of the test suite.

```sh
python -m pip install -r requirements-dev.txt
python -m mypy
python -m unittest discover -s tests -v
```

For the X11 matcher and placement unit tests, install `requirements-x11.txt`
and run `python -m unittest test_skirmish -v`. This test sends no input.

## Other files

- `track_units.py` - experimental unit tracker: finds tanks and rangers on
  screen and marks their trail with red pixels via `pywin32`.
- `draw_on_screen.py` - a small `pywin32` toy that draws a random red
  walk directly on the screen DC.
- `archive.py` - commented-out OpenCV snippets kept for reference.

## Fair play

Offline skirmishes only. Do not use this in multiplayer; automation is
not fair to other players.
