p = '/home/feng/skyward-build/crates/skyward-sys/src/ueventd.rs'
s = open(p, encoding='utf-8').read()

old = """            Err(e) if e.kind() == std::io::ErrorKind::NotFound => continue,
            Err(e) => return Err(e).with_context(|| format!("read {}", dir.display())),"""
new = """            Err(e) if e.kind() == std::io::ErrorKind::NotFound => continue,
            // A folder the phone's policy keeps the recovery from reading,
            // such as /dev/pts, holds no device node the rules name.
            Err(e) if e.kind() == std::io::ErrorKind::PermissionDenied => continue,
            Err(e) => return Err(e).with_context(|| format!("read {}", dir.display())),"""
assert old in s
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: unreadable /dev folders are skipped')
