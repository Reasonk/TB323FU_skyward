p = '/home/feng/skyward-build/crates/skyward-block/src/mount.rs'
s = open(p, encoding='utf-8').read()
old = '    const PARK: &str = "/skyward/park";'
new = ('    // The phone\'s policy keeps the recovery from making folders at the top\n'
       '    // of the ramdisk; the runtime\'s own tmpfs is open to it.\n'
       '    const PARK: &str = "/skyward/run/park";')
assert old in s
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)

p = '/home/feng/skyward-build/crates/skyward-sys/src/clock.rs'
s = open(p, encoding='utf-8').read()
old = 'pub const MOUNT: &str = "/skyward/persist";'
new = 'pub const MOUNT: &str = "/skyward/run/persist";'
assert old in s
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: scratch folders live in the runtime tmpfs')
