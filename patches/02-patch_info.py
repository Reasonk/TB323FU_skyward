import sys

p = '/home/feng/skyward-build/crates/skyward-info/src/lib.rs'
s = open(p, encoding='utf-8').read()

old1 = 'ram_kib: mem_total(&read("/proc/meminfo")?)?,'
new1 = 'ram_kib: read("/proc/meminfo").ok().and_then(|t| mem_total(&t).ok()).unwrap_or(0),'
assert old1 in s, 'meminfo line not found'
s = s.replace(old1, new1, 1)

old2 = 'storage: storage()?,'
new2 = 'storage: storage().unwrap_or(Storage { total: 0, free: None }),'
assert old2 in s, 'storage line not found'
s = s.replace(old2, new2, 1)

open(p, 'w', encoding='utf-8').write(s)
print('patched info: meminfo and storage are best-effort now')
