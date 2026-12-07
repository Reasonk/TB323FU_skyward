import re

p = '/home/feng/skyward-build/crates/skyward-sys/src/sleep.rs'
s = open(p, encoding='utf-8').read()

old = '''    pub fn start() -> Result<Sleeper> {
        fs::write(MEM_SLEEP, "s2idle").with_context(|| format!("write s2idle to {MEM_SLEEP}"))?;'''
new = '''    pub fn start() -> Result<Sleeper> {
        // A phone whose policy keeps the recovery from setting how it
        // suspends goes on with the kernel's own choice.
        if let Err(e) = fs::write(MEM_SLEEP, "s2idle") {
            let _ = crate::kmsg(&format!("sleep: {e}"));
        }'''
assert old in s, 'Sleeper::start not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: mem_sleep is best-effort')
