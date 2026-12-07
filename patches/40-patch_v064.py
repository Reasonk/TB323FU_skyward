p = '/home/feng/skyward-build/crates/skyward/src/ui.rs'
s = open(p, encoding='utf-8').read()

# 1) The panel is never put out, only left at its dimmest: this phone's
#    panel hangs in the kernel when its bias is taken away.
old = '''        let raw = level.map_or(0, |v| ((v.clamp(0.0, 1.0) * self.top as f32).round() as u32).max(1));'''
new = '''        // The panel is left at its dimmest rather than put out: this
        // phone's panel hangs in the kernel when its bias is taken away,
        // and the watchdog then resets the phone.
        let raw = level.map_or(1, |v| ((v.clamp(0.0, 1.0) * self.top as f32).round() as u32).max(1));'''
assert old in s, 'backlight raw not found'
s = s.replace(old, new, 1)

# 2) The display pipeline is left running: no rest, no turn off.
old = '''        } else if self.surface.is_on() {
            // With the backlight off, the panel rests, and the touch
            // controller following it stops drawing power.
            self.surface.rest()?;
            self.rested_at = Some(Instant::now());
        } else if self.rested_at.is_some_and(|at| at.elapsed() >= REST) {
            // Rested long enough, the display goes off: the panel and the
            // display processor feeding it stop drawing power.
            self.surface.turn_off()?;
            self.rested_at = None;
        }'''
new = '''        }
        // The display pipeline stays on with the backlight at its dimmest:
        // this phone's panel hangs the kernel when the pipeline is taken
        // away, at its rest or at its bias, and the watchdog resets it.'''
assert old in s, 'rest/turn_off block not found'
s = s.replace(old, new, 1)

open(p, 'w', encoding='utf-8').write(s)
print('patched: the panel is dimmed, never put out')
