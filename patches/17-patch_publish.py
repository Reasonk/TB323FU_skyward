p = '/home/feng/skyward-build/crates/skyward/src/secure.rs'
s = open(p, encoding='utf-8').read()

old1 = """    fs::set_permissions(into, std::os::unix::fs::PermissionsExt::from_mode(0o755))
        .with_context(|| format!("open {} to every user", into.display()))?;"""
new1 = """    // The phone's policy may keep the recovery from changing the folder's
    // modes, which stand as the ramdisk made them.
    let _ = fs::set_permissions(into, std::os::unix::fs::PermissionsExt::from_mode(0o755));"""
assert old1 in s
s = s.replace(old1, new1, 1)

old2 = """    fs::set_permissions(&to, std::os::unix::fs::PermissionsExt::from_mode(0o644)).with_context(|| format!("let every user read {}", to.display()))?;"""
new2 = """    let _ = fs::set_permissions(&to, std::os::unix::fs::PermissionsExt::from_mode(0o644));"""
assert old2 in s
s = s.replace(old2, new2, 1)

open(p, 'w', encoding='utf-8').write(s)
print('patched: description folder modes are best-effort')
