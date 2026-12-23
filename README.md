# openra-bot

A build-order bot for [OpenRA](https://www.openra.net/) (the open source
Command & Conquer: Red Alert engine). It plays the opening of a skirmish
match hands-free: it watches the screen with OpenCV template matching and
drives the mouse and keyboard with PyAutoGUI / pydirectinput.

This is an experiment, not a finished product. It was written against one
machine's resolution and UI layout, and the template images are tuned to
that setup.

## What it does

Run `bot.py`, switch to the game, and press `t`. The bot then:

1. Deploys the MCV.
2. Builds and places, in order: power plant, barracks, ore refinery, war
   factory, a second power plant, a second ore refinery, service depot.
3. Queues 5 light tanks from the war factory.

Buildings are placed on managed spots in a spiral around the construction
yard. The build times in `bot.py` are halved versions of the in-game
defaults (the originals are kept in a comment).

## Requirements

- Windows. `pydirectinput`, the `keyboard` global hotkey, and the helper
  scripts (`test_bot.py`, `draw_on_screen.py`, which use `pywin32`) are
  all Windows-oriented.
- Python 3, then `pip install -r requirements.txt`.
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

## Other files

- `test_bot.py` - experimental unit tracker: finds tanks and rangers on
  screen and marks their trail with red pixels via `pywin32`.
- `draw_on_screen.py` - a small `pywin32` toy that draws a random red
  walk directly on the screen DC.
- `archive.py` - commented-out OpenCV snippets kept for reference.

## Fair play

Offline skirmishes only. Do not use this in multiplayer; automation is
not fair to other players.


## Code architecture

```mermaid
flowchart TD
    Match["Local OpenRA skirmish"] --> Screen["Screenshot and template matching"]
    PNG["PNG templates from the repository"] --> Screen
    Screen --> Bot["bot.py: scripted opening and placement"]
    Bot --> Input["PyAutoGUI and pydirectinput"]
    Input --> Match
    Screen --> Stop["Stop when a required match is missing"]
```

## Setup

```mermaid
flowchart TD
    Repo["Clone on Windows with Python 3"] --> Deps["pip install -r requirements.txt"]
    Deps --> Start["Open an offline skirmish with the Red Alert mod"]
    Start --> Resolve["Match display resolution and scale to the templates"]
    Resolve --> Run["Run bot.py and follow the README controls"]
```
