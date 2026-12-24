"""Run the original OpenRA opening build order in an offline skirmish."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from importlib import import_module
from pathlib import Path
from time import sleep
from typing import Literal, Protocol, cast

Point = tuple[int, int]
Button = Literal['left', 'right']
BUILDING_SPACING = 75
CONFIDENCE = 0.7
TEMPLATES = Path(__file__).resolve().parent


class Desktop(Protocol):
    """Only the desktop operations the build order needs."""

    def locate(self, template: str) -> Point | None: ...
    def move_to(self, point: Point) -> None: ...
    def click(self, button: Button = 'left') -> None: ...
    def position(self) -> Point: ...
    def wait_for_hotkey(self, key: str) -> None: ...
    def press(self, key: str) -> None: ...
    def press_direct(self, key: str) -> None: ...


class _PyAutoGUI(Protocol):
    ImageNotFoundException: type[Exception]

    def locateCenterOnScreen(self, image: str, *, confidence: float) -> Point | None: ...
    def moveTo(self, x: int, y: int) -> None: ...
    def click(self, *, button: Button) -> None: ...
    def position(self) -> Point: ...


class _Keyboard(Protocol):
    def wait(self, key: str) -> None: ...
    def press(self, key: str) -> None: ...


class _DirectInput(Protocol):
    def press(self, key: str) -> None: ...


class WindowsDesktop:
    """Load Windows/GUI dependencies only when running against the desktop."""

    def __init__(self, templates: Path = TEMPLATES) -> None:
        self.templates = templates
        self._gui = cast(_PyAutoGUI, import_module('pyautogui'))
        self._keyboard = cast(_Keyboard, import_module('keyboard'))
        self._direct = cast(_DirectInput, import_module('pydirectinput'))

    def locate(self, template: str) -> Point | None:
        try:
            position = self._gui.locateCenterOnScreen(
                str(self.templates / template), confidence=CONFIDENCE
            )
        except self._gui.ImageNotFoundException:
            return None
        return None if position is None else (position[0], position[1])

    def move_to(self, point: Point) -> None:
        self._gui.moveTo(*point)

    def click(self, button: Button = 'left') -> None:
        self._gui.click(button=button)

    def position(self) -> Point:
        x, y = self._gui.position()
        return x, y

    def wait_for_hotkey(self, key: str) -> None:
        self._keyboard.wait(key)

    def press(self, key: str) -> None:
        self._keyboard.press(key)

    def press_direct(self, key: str) -> None:
        self._direct.press(key)


@dataclass(frozen=True)
class Building:
    name: str
    templates: tuple[str, ...]
    delay: float


# Timings used by the original script, shortened from the in-game defaults.
POWER_PLANT = Building('power plant', ('power_plant_menu.png', 'power_plant_menu2.png', 'power_plant_menu_3.png'), 4)
BARRACKS = Building('barracks', ('allied_barracks_menu_1.png', 'allied_barracks_menu_2.png'), 6)
ORE_REFINERY = Building('ore refinery', ('ore_menu_1.png',), 17)
WAR_FACTORY = Building('war factory', ('war_factory_menu_1.png',), 24)
SERVICE_DEPOT = Building('service depot', ('service_depot_menu_1.png',), 14.5)
BUILD_ORDER = (POWER_PLANT, BARRACKS, ORE_REFINERY, WAR_FACTORY, POWER_PLANT, ORE_REFINERY, SERVICE_DEPOT)
LIGHT_TANK_BUILD_TIME = 9


def require_template(desktop: Desktop, templates: Sequence[str], label: str) -> Point:
    """Try templates in order and abort before clicking if none match."""
    for template in templates:
        point = desktop.locate(template)
        if point is not None:
            return point
    raise SystemExit(f'cannot find {label} on screen; aborting build order')


def placement_spots(origin: Point) -> tuple[Point, ...]:
    """Eight positions around the yard in the original placement order."""
    x, y = origin
    return tuple(
        (x + dx * BUILDING_SPACING, y + dy * BUILDING_SPACING)
        for dx, dy in ((-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1))
    )


def run_build_order(desktop: Desktop, *, pause: Callable[[float], None] = sleep) -> None:
    print('Bot initialized')
    desktop.wait_for_hotkey('t')
    print('Starting Tank Build order')
    print('Deploying MCV')
    desktop.move_to(require_template(desktop, ('mcv.png', 'mcv_grass.png', 'mcv_grass2.png'), 'the MCV'))
    desktop.click()
    desktop.click('right')
    desktop.press('q')
    desktop.press('q')
    desktop.press_direct('q')
    desktop.press_direct('q')
    spots = placement_spots(desktop.position())

    pause(1)
    for building, spot in zip(BUILD_ORDER, spots):
        print(f'Deploying {building.name}')
        desktop.move_to(require_template(desktop, building.templates, f'the {building.name} menu icon'))
        desktop.click()
        pause(building.delay)
        desktop.click()
        desktop.move_to(spot)
        desktop.click()

    desktop.move_to(require_template(
        desktop, ('tank_context_menu.png', 'tank_context_menu_2.png'), 'the tank context menu icon'
    ))
    desktop.click()
    desktop.move_to(require_template(
        desktop, ('light_tank_menu_1.png', 'light_tank_menu_2.png'), 'the light tank menu icon'
    ))
    amount = 5
    print(f'Building {amount} Light Tanks')
    for _ in range(amount):
        desktop.click()
    pause(LIGHT_TANK_BUILD_TIME * amount)
    desktop.press_direct('q')


def main() -> None:
    run_build_order(WindowsDesktop())


if __name__ == '__main__':
    main()
