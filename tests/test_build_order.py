from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from bot import Button, Point, WindowsDesktop, placement_spots, require_template, run_build_order


class FakeDesktop:
    def __init__(self, matches: dict[str, Point]) -> None:
        self.matches = matches
        self.events: list[tuple[str, str | Point | float]] = []

    def locate(self, template: str) -> Point | None:
        self.events.append(('locate', template))
        return self.matches.get(template)

    def move_to(self, point: Point) -> None:
        self.events.append(('move', point))

    def click(self, button: Button = 'left') -> None:
        self.events.append(('click', button))

    def position(self) -> Point:
        return (500, 500)

    def wait_for_hotkey(self, key: str) -> None:
        self.events.append(('wait', key))

    def press(self, key: str) -> None:
        self.events.append(('press', key))

    def press_direct(self, key: str) -> None:
        self.events.append(('direct', key))

    def pause(self, seconds: float) -> None:
        self.events.append(('pause', seconds))


class BuildOrderTests(unittest.TestCase):
    def test_template_fallback_stops_at_first_match(self) -> None:
        desktop = FakeDesktop({'fallback.png': (0, 0), 'later.png': (1, 1)})
        self.assertEqual(require_template(desktop, ('missing.png', 'fallback.png', 'later.png'), 'building'), (0, 0))
        self.assertEqual(desktop.events, [('locate', 'missing.png'), ('locate', 'fallback.png')])

    def test_placement_order_and_spacing(self) -> None:
        self.assertEqual(placement_spots((500, 500)), (
            (425, 425), (425, 500), (425, 575), (500, 575),
            (575, 575), (575, 500), (575, 425), (500, 425),
        ))

    def test_missing_mcv_aborts_before_input(self) -> None:
        desktop = FakeDesktop({})
        with self.assertRaisesRegex(SystemExit, 'cannot find the MCV'):
            run_build_order(desktop, pause=desktop.pause)
        self.assertEqual(desktop.events, [
            ('wait', 't'), ('locate', 'mcv.png'), ('locate', 'mcv_grass.png'), ('locate', 'mcv_grass2.png'),
        ])

    def test_missing_menu_aborts_before_more_clicks(self) -> None:
        desktop = FakeDesktop({'mcv.png': (500, 500)})
        with self.assertRaisesRegex(SystemExit, 'cannot find the power plant menu icon'):
            run_build_order(desktop, pause=desktop.pause)
        self.assertEqual([value for action, value in desktop.events if action == 'click'], ['left', 'right'])

    def test_build_order_and_tank_queue(self) -> None:
        menu_items: dict[str, Point] = {
            'mcv.png': (500, 500), 'power_plant_menu2.png': (300, 10),
            'allied_barracks_menu_1.png': (300, 20), 'ore_menu_1.png': (300, 30),
            'war_factory_menu_1.png': (300, 40), 'service_depot_menu_1.png': (300, 50),
            'tank_context_menu.png': (300, 60), 'light_tank_menu_1.png': (300, 70),
        }
        desktop = FakeDesktop(menu_items)
        run_build_order(desktop, pause=desktop.pause)
        self.assertEqual([value for action, value in desktop.events if action == 'move'], [
            (500, 500), (300, 10), (425, 425), (300, 20), (425, 500),
            (300, 30), (425, 575), (300, 40), (500, 575), (300, 10),
            (575, 575), (300, 30), (575, 500), (300, 50), (575, 425), (300, 60), (300, 70),
        ])
        self.assertEqual([value for action, value in desktop.events if action == 'pause'],
                         [1, 4, 6, 17, 24, 4, 17, 14.5, 45])
        self.assertEqual(desktop.events[-8:], [
            ('move', (300, 70)), *([('click', 'left')] * 5), ('pause', 45), ('direct', 'q'),
        ])


class WindowsDesktopTests(unittest.TestCase):
    def test_missing_image_is_normalised_without_swallowing_other_errors(self) -> None:
        class ImageNotFound(Exception):
            pass

        gui = Mock(ImageNotFoundException=ImageNotFound)
        lookup = gui.locateCenterOnScreen
        lookup.side_effect = [ImageNotFound, (12, 34), OSError('missing file')]
        root = Path('templates')
        with patch('bot.import_module', side_effect=[gui, Mock(), Mock()]):
            desktop = WindowsDesktop(root)
        self.assertIsNone(desktop.locate('first.png'))
        lookup.assert_called_once_with(str(root / 'first.png'), confidence=0.7)
        self.assertEqual(desktop.locate('second.png'), (12, 34))
        with self.assertRaisesRegex(OSError, 'missing file'):
            desktop.locate('broken.png')
