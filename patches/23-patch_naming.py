p = '/home/feng/skyward-build/crates/skyward/src/keys.rs'
s = open(p, encoding='utf-8').read()

old = """    let unnamed = naming::steps(&phone)?;
    if !unnamed.is_empty() {
        name(&unnamed)?;
        phone = read(slot, libraries)?;
    }"""
new = """    let unnamed = naming::steps(&phone)?;
    if !unnamed.is_empty() {
        // Running the phone's own scripts to name its builds needs what the
        // recovery's policy may not let it run; what they would set stays
        // unset, and the partitions are read as the phone has them.
        match name(&unnamed) {
            Ok(()) => phone = read(slot, libraries)?,
            Err(e) => {
                let _ = skyward_sys::kmsg(&format!("the phone's own names were not set: {e:#}"));
            }
        }
    }"""
assert old in s, 'naming block not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: naming the builds is best-effort')
