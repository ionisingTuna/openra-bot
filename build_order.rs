#![cfg_attr(not(any(windows, test)), allow(dead_code))]

use std::time::Duration;

pub type Result<T> = std::result::Result<T, String>;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Point(pub i32, pub i32);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Size(pub i32, pub i32);

impl Size {
    pub fn contains(self, Point(x, y): Point) -> bool {
        x >= 0 && y >= 0 && x < self.0 && y < self.1
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Target {
    Mcv,
    Yard,
    Power,
    Barracks,
    Refinery,
    Factory,
    Depot,
    Vehicles,
    Tank,
}

impl Target {
    #[cfg(windows)]
    pub const ALL: [Self; 9] = [
        Self::Mcv,
        Self::Yard,
        Self::Power,
        Self::Barracks,
        Self::Refinery,
        Self::Factory,
        Self::Depot,
        Self::Vehicles,
        Self::Tank,
    ];

    pub fn label(self) -> &'static str {
        match self {
            Self::Mcv => "MCV",
            Self::Yard => "deployed construction yard",
            Self::Power => "power plant",
            Self::Barracks => "barracks",
            Self::Refinery => "ore refinery",
            Self::Factory => "war factory",
            Self::Depot => "service depot",
            Self::Vehicles => "vehicle production tab",
            Self::Tank => "light tank",
        }
    }

    #[cfg(windows)]
    pub fn templates(self) -> &'static [&'static str] {
        match self {
            Self::Mcv => &["mcv.png", "mcv_grass.png", "mcv_grass2.png"],
            Self::Yard => &[
                "deployed_mcv_grass_1.png",
                "deployed_mcv_grass_2.png",
                "deployed_mcv_grass_3.png",
                "deployed_mcv_grass_4.png",
            ],
            Self::Power => &[
                "power_plant_menu.png",
                "power_plant_menu2.png",
                "power_plant_menu_3.png",
            ],
            Self::Barracks => &["allied_barracks_menu_1.png", "allied_barracks_menu_2.png"],
            Self::Refinery => &["ore_menu_1.png"],
            Self::Factory => &["war_factory_menu_1.png"],
            Self::Depot => &["service_depot_menu_1.png"],
            Self::Vehicles => &["tank_context_menu.png", "tank_context_menu_2.png"],
            Self::Tank => &["light_tank_menu_1.png", "light_tank_menu_2.png"],
        }
    }
}

pub const BUILDINGS: [(Target, u64); 7] = [
    (Target::Power, 4_000),
    (Target::Barracks, 6_000),
    (Target::Refinery, 17_000),
    (Target::Factory, 24_000),
    (Target::Power, 4_000),
    (Target::Refinery, 17_000),
    (Target::Depot, 14_500),
];
pub const TANK_COUNT: usize = 5;
const PLACEMENT_ORDER: [(i32, i32); 7] =
    [(-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1)];

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Button {
    Left,
    Right,
}

pub trait Desktop {
    fn find(&mut self, target: Target, timeout: Duration) -> Result<Point>;
    fn click(&mut self, point: Point, button: Button) -> Result<()>;
    fn buildings_tab(&mut self) -> Result<()>;
    fn wait(&mut self, duration: Duration) -> Result<()>;
    fn size(&self) -> Size;
}

pub fn slots(center: Point, spacing: i32, size: Size) -> Result<[Point; 7]> {
    let mut points = [center; 7];
    for ((dx, dy), point) in PLACEMENT_ORDER.into_iter().zip(&mut points) {
        *point = Point(center.0 + dx * spacing, center.1 + dy * spacing);
        if !size.contains(*point) {
            return Err(format!(
                "building spot outside game client at {point:?}; centre the camera and restart"
            ));
        }
    }
    Ok(points)
}

pub fn run(desktop: &mut impl Desktop, spacing: i32, delay_scale: f64) -> Result<()> {
    let normal = Duration::from_secs(3);
    let mcv = desktop.find(Target::Mcv, normal)?;
    // Check the initial camera framing before issuing the first input.
    slots(mcv, spacing, desktop.size())?;
    desktop.click(mcv, Button::Left)?;
    desktop.click(mcv, Button::Right)?;
    let yard = desktop.find(Target::Yard, Duration::from_secs(8))?;
    let locations = slots(yard, spacing, desktop.size())?;
    desktop.buildings_tab()?;
    desktop.wait(Duration::from_millis(300))?;

    for ((building, delay_ms), position) in BUILDINGS.into_iter().zip(locations) {
        println!("Building {}", building.label());
        let icon = desktop.find(building, normal)?;
        desktop.click(icon, Button::Left)?;
        desktop.wait(Duration::from_millis(delay_ms).mul_f64(delay_scale))?;
        // Use a fresh match before selecting the finished building for placement.
        let icon = desktop.find(building, normal)?;
        desktop.click(icon, Button::Left)?;
        desktop.wait(Duration::from_millis(180))?;
        desktop.click(position, Button::Left)?;
        desktop.wait(Duration::from_millis(250))?;
    }

    let vehicles = desktop.find(Target::Vehicles, normal)?;
    desktop.click(vehicles, Button::Left)?;
    let tank = desktop.find(Target::Tank, normal)?;
    println!("Queuing {TANK_COUNT} light tanks");
    for _ in 0..TANK_COUNT {
        desktop.click(tank, Button::Left)?;
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[derive(Clone, Debug, PartialEq, Eq)]
    enum Action {
        Find(Target),
        Click(Point, Button),
        Buildings,
        Wait(Duration),
    }

    #[derive(Default)]
    struct Fake {
        actions: Vec<Action>,
        missing: Option<Target>,
        cancel_on_wait: bool,
        mcv_near_edge: bool,
    }

    const CENTER: Point = Point(600, 400);
    const ICON: Point = Point(1_100, 200);

    impl Desktop for Fake {
        fn find(&mut self, target: Target, _: Duration) -> Result<Point> {
            self.actions.push(Action::Find(target));
            if self.missing == Some(target) {
                return Err(target.label().into());
            }
            Ok(match target {
                Target::Mcv if self.mcv_near_edge => Point(10, 10),
                Target::Mcv | Target::Yard => CENTER,
                _ => ICON,
            })
        }
        fn click(&mut self, point: Point, button: Button) -> Result<()> {
            self.actions.push(Action::Click(point, button));
            Ok(())
        }
        fn buildings_tab(&mut self) -> Result<()> {
            self.actions.push(Action::Buildings);
            Ok(())
        }
        fn wait(&mut self, duration: Duration) -> Result<()> {
            self.actions.push(Action::Wait(duration));
            if self.cancel_on_wait {
                Err("cancelled".into())
            } else {
                Ok(())
            }
        }
        fn size(&self) -> Size {
            Size(1_200, 800)
        }
    }

    #[test]
    fn original_opening_order_and_five_tanks() {
        let mut d = Fake::default();
        run(&mut d, 75, 1.0).unwrap();
        let finds: Vec<_> = d
            .actions
            .iter()
            .filter_map(|action| match action {
                Action::Find(target) => Some(*target),
                _ => None,
            })
            .collect();
        assert_eq!(
            finds,
            [
                Target::Mcv,
                Target::Yard,
                Target::Power,
                Target::Power,
                Target::Barracks,
                Target::Barracks,
                Target::Refinery,
                Target::Refinery,
                Target::Factory,
                Target::Factory,
                Target::Power,
                Target::Power,
                Target::Refinery,
                Target::Refinery,
                Target::Depot,
                Target::Depot,
                Target::Vehicles,
                Target::Tank
            ]
        );
        let tail = d
            .actions
            .iter()
            .rev()
            .take_while(|&a| *a == Action::Click(ICON, Button::Left))
            .count();
        assert_eq!(tail, 5);
        let positions: Vec<_> = d
            .actions
            .iter()
            .filter_map(|a| match a {
                Action::Click(p, Button::Left) if *p != ICON && *p != CENTER => Some(*p),
                _ => None,
            })
            .collect();
        assert_eq!(positions, slots(CENTER, 75, d.size()).unwrap());
        assert_eq!(positions[0], Point(525, 325));
        assert_eq!(positions[6], Point(675, 325));
    }

    #[test]
    fn no_click_without_mcv_or_room_to_build() {
        for mut desktop in [
            Fake {
                missing: Some(Target::Mcv),
                ..Fake::default()
            },
            Fake {
                mcv_near_edge: true,
                ..Fake::default()
            },
        ] {
            assert!(run(&mut desktop, 75, 1.0).is_err());
            assert_eq!(desktop.actions, [Action::Find(Target::Mcv)]);
        }
    }

    #[test]
    fn no_building_if_deploy_is_unconfirmed() {
        let mut d = Fake {
            missing: Some(Target::Yard),
            ..Fake::default()
        };
        assert!(run(&mut d, 75, 1.0).is_err());
        assert_eq!(d.actions.last(), Some(&Action::Find(Target::Yard)));
        assert_eq!(d.actions.len(), 4);
    }

    #[test]
    fn stops_on_missing_icon_or_cancelled_wait() {
        let mut d = Fake {
            missing: Some(Target::Factory),
            ..Fake::default()
        };
        assert_eq!(run(&mut d, 75, 1.0), Err("war factory".into()));
        assert_eq!(d.actions.last(), Some(&Action::Find(Target::Factory)));
        let mut d = Fake {
            cancel_on_wait: true,
            ..Fake::default()
        };
        assert_eq!(run(&mut d, 75, 1.0), Err("cancelled".into()));
        assert_eq!(
            d.actions.last(),
            Some(&Action::Wait(Duration::from_millis(300)))
        );
    }
}
