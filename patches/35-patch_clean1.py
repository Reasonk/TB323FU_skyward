import re

S = '/home/feng/skyward-build/crates'

# ---------------- config: the phone's own display and motor fields ----------------
p = f'{S}/skyward-config/src/lib.rs'
s = open(p, encoding='utf-8').read()
old = '''    #[serde(default)]
    pub corner_radius: u32,
}'''
new = '''    #[serde(default)]
    pub corner_radius: u32,
    /// The raw backlight level the panel's normal maximum is, where the
    /// phone's own configuration gives it and its node cannot be read.
    #[serde(default)]
    pub backlight_normal_max: Option<u32>,
    /// Keep the panel lit while the recovery runs, as the phone's own
    /// system keeps it.
    #[serde(default)]
    pub keep_display_active: bool,
    /// Blank the panel by turning its display pipeline off, which this
    /// phone's panel needs for the whole of the blank.
    #[serde(default)]
    pub direct_display_power: bool,
    /// Turn the backlight off and on as the panel blanks and wakes.
    #[serde(default)]
    pub backlight_power_control: bool,
    /// Keep the phone awake: the recovery never lets it sleep.
    #[serde(default)]
    pub keep_system_awake: bool,
}'''
assert old in s, 'Display struct end not found'
s = s.replace(old, new, 1)

old = '''    /// The vibration motor's click, on phones that have one.
    #[serde(default)]
    pub haptics: Option<Haptics>,'''
new = '''    /// The vibration motor's click, on phones that have one.
    #[serde(default)]
    pub haptics: Option<Haptics>,
    /// Motors on the phone's LED class, as its own kernel drivers expose
    /// them, on phones whose motors are driven that way.
    #[serde(default)]
    pub led_haptics: Option<LedHaptics>,'''
assert old in s, 'haptics field not found'
s = s.replace(old, new, 1)

old = '''pub struct Strength {
    pub lightest: f32,
    pub strongest: f32,
}'''
new = '''pub struct Strength {
    pub lightest: f32,
    pub strongest: f32,
}

/// Motors on the phone's LED class, each a folder that takes a duration, a
/// gain and a word to play them, as the phone's own drivers expose them.
#[derive(Debug, Clone, PartialEq, Deserialize)]
pub struct LedHaptics {
    #[serde(default)]
    pub motors: Vec<std::path::PathBuf>,
    pub strength: Strength,
}'''
assert old in s, 'Strength struct not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)

# ---------------- UI: the phone's own screen-off default ----------------
p = f'{S}/skyward-ui/src/app/state.rs'
s = open(p, encoding='utf-8').read()
assert '            screen_off: 6,' in s, 'screen_off default not found'
s = s.replace('            screen_off: 6,', '            screen_off: 3,', 1)
open(p, 'w', encoding='utf-8').write(s)

# ---------------- UI: the charging screen goes dark only where it did ----------------
p = f'{S}/skyward-ui/src/app/power.rs'
s = open(p, encoding='utf-8').read()
assert 'self.charging = Some(Charging { since: now, shown, dark_after: false });' in s
s = s.replace('self.charging = Some(Charging { since: now, shown, dark_after: false });',
              'self.charging = Some(Charging { since: now, shown, dark_after: dark });', 1)
open(p, 'w', encoding='utf-8').write(s)

# ---------------- input: write where the phone's policy allows it ----------------
p = f'{S}/skyward/src/input.rs'
s = open(p, encoding='utf-8').read()
old = '''            let dev = match std::fs::OpenOptions::new().read(true).open(&path) {'''
new = '''            // The phone's policy may let the recovery read its devices and
            // not write them, as the phone's own rules do for some drivers;
            // the touches are read alone then.
            let opened = std::fs::OpenOptions::new().read(true).write(true).open(&path).or_else(|e| {
                if e.kind() == std::io::ErrorKind::PermissionDenied {
                    std::fs::OpenOptions::new().read(true).open(&path)
                } else {
                    Err(e)
                }
            });
            let dev = match opened {'''
assert old in s, 'input open not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)

print('config, state, power, input patched')
