p = '/home/feng/skyward-build/crates/skyward/src/secure.rs'
s = open(p, encoding='utf-8').read()

old = """    if !untold.is_empty() {
        fs::write(&to, skyward_programs::description::offering(&untold)?).with_context(|| format!("write {}", to.display()))?;"""
new = """    if !untold.is_empty() {
        let _ = skyward_sys::kmsg(&format!("services not described: {}", untold.join(", ")));
        fs::write(&to, skyward_programs::description::offering(&untold)?).with_context(|| format!("write {}", to.display()))?;"""
assert old in s
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: the services not described are logged')
