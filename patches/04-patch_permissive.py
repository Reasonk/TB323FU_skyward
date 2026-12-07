import re

p = '/home/feng/skyward-build/crates/skyward/src/main.rs'
s = open(p, encoding='utf-8').read()

old = """    let run = || -> Result<()> {
        // Open to the programs the recovery runs as other users, the
        // supplicant among them, whatever the umask."""
new = """    let run = || -> Result<()> {
        // The stock policy of this phone does not let the recovery domain
        // read the sysfs and proc files the UI needs, so run permissive as
        // custom recoveries do on phones whose policy was not patched.
        let _ = std::fs::write("/sys/fs/selinux/enforce", b"0");
        // Open to the programs the recovery runs as other users, the
        // supplicant among them, whatever the umask."""
assert old in s, 'run closure start not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: SELinux permissive at recovery start')
