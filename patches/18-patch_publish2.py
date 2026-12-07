import os

p = '/home/feng/skyward-build/crates/skyward/src/secure.rs'
s = open(p, encoding='utf-8').read()

old = """    let untold: Vec<String> = wanted.iter().filter(|name| !told.contains(name)).cloned().collect();
    fs::write(&to, skyward_programs::description::offering(&untold)?).with_context(|| format!("write {}", to.display()))?;"""
new = """    let untold: Vec<String> = wanted.iter().filter(|name| !told.contains(name)).cloned().collect();
    // A manifest the recovery ships with already tells of every service
    // wanted, and the folder the recovery publishes into may be one its
    // policy keeps it from writing.
    if !untold.is_empty() {
        fs::write(&to, skyward_programs::description::offering(&untold)?).with_context(|| format!("write {}", to.display()))?;
    }"""
assert old in s
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: nothing is written when the shipped manifests tell of all')
