S = '/home/feng/skyward-build/crates'

# ---------------- haptics: the phone's LED motors, beside the force-feedback ones ----------------
p = f'{S}/skyward/src/haptics.rs'
s = open(p, encoding='utf-8').read()
s += '''
/// Motors on the phone's LED class, as its own drivers expose them: each
/// folder takes the duration of a pulse, its gain and the word that plays
/// it, and the driver brings the motor to rest on its own.
pub struct Leds {
    motors: Vec<PathBuf>,
    lightest: f32,
    strongest: f32,
}

impl Leds {
    pub fn open(cfg: &skyward_config::LedHaptics) -> Result<Leds> {
        ensure!(!cfg.motors.is_empty(), "[led_haptics] names no motors");
        ensure!(cfg.strength.strongest > 0.0 && cfg.strength.strongest <= 1.0, "[led_haptics] the strongest strength has to be above 0 and at most 1");
        ensure!(cfg.strength.lightest <= cfg.strength.strongest, "[led_haptics] the lightest strength has to rise to no more than the strongest");
        Ok(Leds { motors: cfg.motors.clone(), lightest: cfg.strength.lightest, strongest: cfg.strength.strongest })
    }

    fn play(&mut self, share: f32, ms: u64) -> Result<Duration> {
        let gain = (share.clamp(0.0, 1.0) * 255.0).round() as u32;
        for motor in &self.motors {
            let write = |name: &str, value: &str| -> Result<()> {
                let path = motor.join(name);
                fs::write(&path, value).with_context(|| format!("write {}", path.display()))
            };
            write("duration", &ms.to_string())?;
            write("gain", &gain.to_string())?;
            write("activate", "1")?;
        }
        Ok(Duration::from_millis(ms))
    }

    pub fn click(&mut self, position: f32) -> Result<Duration> {
        let share = self.lightest + (self.strongest - self.lightest) * position.clamp(0.0, 1.0);
        self.play(share, 40)
    }

    pub fn ticks(&mut self) -> Result<Duration> {
        self.play(self.lightest.max(0.3), 20)
    }
}

/// The motor the pages play: the phone's force-feedback driver, or its LED
/// class.
pub enum Motor {
    Ffb(Haptics),
    Leds(Leds),
}

impl Motor {
    /// The motor the configuration names: the LED class where it names its
    /// motors there, and the force-feedback driver otherwise.
    pub fn open(cfg: &skyward_config::DeviceConfig) -> Result<Option<Motor>> {
        if let Some(led) = &cfg.led_haptics {
            return Ok(Some(Motor::Leds(Leds::open(led)?)));
        }
        Ok(cfg.haptics.as_ref().map(Haptics::open).transpose()?.map(Motor::Ffb))
    }

    pub fn click(&mut self, position: f32) -> Result<Duration> {
        match self {
            Motor::Ffb(h) => h.click(position),
            Motor::Leds(l) => l.click(position),
        }
    }

    pub fn ticks(&mut self) -> Result<Duration> {
        match self {
            Motor::Ffb(h) => h.ticks(),
            Motor::Leds(l) => l.ticks(),
        }
    }
}
'''
open(p, 'w', encoding='utf-8').write(s)

# ---------------- ui: motors, backlight maximum, the phone's screen-off policy ----------------
p = f'{S}/skyward/src/ui.rs'
s = open(p, encoding='utf-8').read()

assert 'use crate::haptics::Haptics;' in s
s = s.replace('use crate::haptics::Haptics;', 'use crate::haptics::Motor;', 1)

old = '''    fn open() -> Result<Self> {'''
new = '''    fn open(cfg: &DeviceConfig) -> Result<Self> {'''
assert old in s, 'Backlight::open not found'
s = s.replace(old, new, 1)

old = '''        let top = normal_max(read("max_brightness")?)?;'''
new = '''        let max = read("max_brightness")?;
        // The phone's own configuration gives the panel's normal maximum
        // where its node in the device tree cannot be read.
        let top = match cfg.display.backlight_normal_max {
            Some(level) if level > 0 && level <= max => level,
            _ => normal_max(max)?,
        };'''
assert old in s
s = s.replace(old, new, 1)

old = '''    haptics: Option<Haptics>,'''
new = '''    haptics: Option<Motor>,'''
assert old in s
s = s.replace(old, new, 1)

old = '''        let haptics = cfg.haptics.as_ref().map(Haptics::open).transpose()?;'''
new = '''        let haptics = Motor::open(cfg)?;'''
assert old in s
s = s.replace(old, new, 1)

old = '''        app.take_settings(kept.settings(), named);'''
new = '''        app.take_settings(kept.settings(), named);
        // The phone's own system keeps the panel lit while the recovery
        // runs, as the recovery this image was built for did.
        if cfg.display.keep_display_active {
            app.state.screen_off = skyward_ui::app::SCREEN_OFF.len() - 1;
        }'''
assert old in s
s = s.replace(old, new, 1)

old = '''    fn may_sleep(&self) -> Result<bool> {'''
new = '''    fn may_sleep(&self) -> Result<bool> {
        if self.cfg.display.keep_system_awake {
            return Ok(false);
        }'''
assert old in s
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)

print('haptics and ui patched')
