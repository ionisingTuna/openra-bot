# openra-bot

A build-order bot for [OpenRA](https://www.openra.net/) (the open source
Command & Conquer: Red Alert engine). It plays the opening of a skirmish
match hands-free: it watches the screen with OpenCV template matching and
drives the mouse and keyboard with PyAutoGUI / pydirectinput.

This is an experiment, not a finished product. It was written against one
machine's resolution and UI layout, and the template images are tuned to
that setup.

## Screenshots

Synthetic examples with fictional data.

![Synthetic opening base layout with buildings around the construction yard](screenshots/base-layout.png)

![Synthetic opening build order checklist for an offline skirmish](screenshots/build-order.png)

## What it does

Run `bot.py`, switch to the game, and press `t`. The bot then:

1. Deploys the MCV.
2. Builds and places, in order: power plant, barracks, ore refinery, war
   factory, a second power plant, a second ore refinery, service depot.
3. Queues 5 light tanks from the war factory.

Buildings are placed in preset spots around the construction yard. The
build waits in `bot.py` retain the original shortened timings.

## Requirements

- Windows. `pydirectinput`, the `keyboard` global hotkey, and the helper
  scripts (`track_units.py`, `draw_on_screen.py`, which use `pywin32`) are
  all Windows-oriented.
- Python 3.10 or later, then `pip install -r requirements.txt`.
- OpenRA with the Red Alert mod, in a skirmish match as the Allies on a
  grassy map (the building-placement templates are grass tiles).
- The `keyboard` library may need the terminal to run as administrator.

## The catch: template images

Every click is guided by matching one of the PNG templates in this repo
against the screen (`confidence = 0.7`). Those templates were captured on
the author's machine. On a different resolution, UI scale, or OpenRA
version they will not match, and the bot will abort with a "cannot find"
message. To run it yourself, expect to re-capture the templates on your
own setup.

If a template cannot be found the bot stops with a clear message rather
than clicking blind.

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

## Other files

- `track_units.py` - experimental unit tracker: finds tanks and rangers on
  screen and marks their trail with red pixels via `pywin32`.
- `draw_on_screen.py` - a small `pywin32` toy that draws a random red
  walk directly on the screen DC.
- `archive.py` - commented-out OpenCV snippets kept for reference.

## Fair play

Offline skirmishes only. Do not use this in multiplayer; automation is
not fair to other players.
