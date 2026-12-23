mod build_order;
mod vision;
#[cfg(windows)]
mod windows;

use build_order::{BUILDINGS, Result, TANK_COUNT, Target};
use std::{
    env,
    path::{Path, PathBuf},
    process::ExitCode,
};

const DEFAULT_CONFIDENCE: f64 = 0.85;
const HELP: &str = "openra-bot

  openra-bot plan
  openra-bot match <screenshot.png> <template.png> [--confidence 0.85]
  openra-bot run --offline-skirmish [--templates .] [--spacing 75]
      [--delay-scale 1.0] [--confidence 0.85] [--window-title TITLE]

Run is Windows-only. Use only in offline Allied Red Alert skirmishes.
Press and release T with OpenRA focused to start; press Esc to stop.";

#[derive(Debug)]
struct Settings {
    templates: PathBuf,
    spacing: i32,
    delay_scale: f64,
    confidence: f64,
    title: Option<String>,
}

fn number<T>(name: &str, input: &str, lower: T, upper: T) -> Result<T>
where
    T: std::str::FromStr + PartialOrd + std::fmt::Display,
{
    let v: T = input
        .parse()
        .map_err(|_| format!("{name} must be a number"))?;
    if !(lower..=upper).contains(&v) {
        return Err(format!("{name} is out of range"));
    }
    Ok(v)
}

fn settings(args: &[String]) -> Result<Settings> {
    let mut s = Settings {
        templates: ".".into(),
        spacing: 75,
        delay_scale: 1.0,
        confidence: DEFAULT_CONFIDENCE,
        title: None,
    };
    let mut consent = false;
    let mut args = args.iter();
    while let Some(arg) = args.next() {
        if arg == "--offline-skirmish" {
            consent = true;
            continue;
        }
        let value = args
            .next()
            .filter(|v| !v.starts_with("--"))
            .ok_or_else(|| format!("{arg} needs a value"))?;
        match arg.as_str() {
            "--templates" => s.templates = value.into(),
            "--spacing" => s.spacing = number(arg, value, 20, 1_000)?,
            "--delay-scale" => s.delay_scale = number(arg, value, 0.5, 10.0)?,
            "--confidence" => s.confidence = number(arg, value, 0.70, 1.0)?,
            "--window-title" if !value.trim().is_empty() => s.title = Some(value.clone()),
            _ => return Err(format!("invalid option: {arg}")),
        }
    }
    if !consent {
        return Err("run requires --offline-skirmish".into());
    }
    Ok(s)
}

fn main() -> ExitCode {
    let args: Vec<_> = env::args().skip(1).collect();
    match entry(&args) {
        Ok(()) => ExitCode::SUCCESS,
        Err(e) => {
            eprintln!("openra-bot: {e}");
            ExitCode::FAILURE
        }
    }
}

fn entry(args: &[String]) -> Result<()> {
    match args.first().map(String::as_str) {
        None | Some("--help" | "-h" | "help") => println!("{HELP}"),
        Some("--version") if args.len() == 1 => {
            println!("openra-bot {}", env!("CARGO_PKG_VERSION"))
        }
        Some("plan") if args.len() == 1 => {
            println!("1. Deploy the Allied MCV and find the construction yard.");
            for (i, (target, delay)) in BUILDINGS.into_iter().enumerate() {
                println!(
                    "{}. Build and place {} ({} s baseline wait).",
                    i + 2,
                    target.label(),
                    delay as f64 / 1_000.0
                );
            }
            println!(
                "9. Open {} and queue {TANK_COUNT} light tanks.",
                Target::Vehicles.label()
            );
        }
        Some("match") => {
            let (shot, pattern, confidence) = match &args[1..] {
                [shot, pattern] => (shot, pattern, DEFAULT_CONFIDENCE),
                [shot, pattern, flag, n] if flag == "--confidence" => {
                    (shot, pattern, number(flag, n, 0.70, 1.0)?)
                }
                _ => return Err(
                    "usage: openra-bot match <screenshot.png> <template.png> [--confidence 0.85]"
                        .into(),
                ),
            };
            let screen = vision::read_png(Path::new(shot))?;
            let template = vision::Template::new(vision::read_png(Path::new(pattern))?)?;
            let hit = template
                .locate(&screen, confidence, || Ok(()))?
                .ok_or_else(|| format!("no template match at confidence {confidence:.2}"))?;
            println!(
                "Match at ({}, {}), score {:.3}",
                hit.point.0, hit.point.1, hit.score
            );
        }
        Some("run") => {
            let config = settings(&args[1..])?;
            #[cfg(windows)]
            windows::run(config)?;
            #[cfg(not(windows))]
            {
                drop(config);
                return Err(
                    "live capture and input require Windows; plan and match work here".into(),
                );
            }
        }
        _ => return Err("unknown command; see --help".into()),
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    fn arguments(args: &[&str]) -> Vec<String> {
        args.iter().map(|s| (*s).to_owned()).collect()
    }

    #[test]
    fn live_run_requires_offline_acknowledgement() {
        assert!(settings(&[]).is_err());
        let cfg = settings(&arguments(&[
            "--offline-skirmish",
            "--delay-scale",
            "2",
            "--spacing",
            "90",
        ]))
        .unwrap();
        assert_eq!(cfg.delay_scale, 2.0);
        assert_eq!(cfg.spacing, 90);
    }

    #[test]
    fn rejects_unbounded_or_non_numeric_settings() {
        for (flag, val) in [
            ("--confidence", "NaN"),
            ("--spacing", "0"),
            ("--delay-scale", "inf"),
            ("--delay-scale", "0.4"),
            ("--unknown", "1"),
        ] {
            assert!(settings(&arguments(&["--offline-skirmish", flag, val])).is_err());
        }
    }
}
