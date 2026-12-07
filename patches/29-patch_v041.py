p = '/home/feng/skyward-build/crates/skyward-info/src/lib.rs'
s = open(p, encoding='utf-8').read()

old = '''fn ram_total() -> u64 {
    for path in ["/skyward/run/meminfo", "/proc/meminfo"] {
        if let Ok(text) = read(path)
            && let Ok(kib) = mem_total(&text)
        {
            return kib;
        }
    }
    0
}'''
new = '''fn ram_total() -> u64 {
    for path in ["/skyward/run/meminfo", "/proc/meminfo"] {
        if let Ok(text) = read(path)
            && let Ok(kib) = mem_total(&text)
        {
            return kib;
        }
    }
    // The phone's policy may keep the recovery from reading the file at
    // all, as it does here; the kernel answers the same question itself.
    let mut info: libc::sysinfo = unsafe { std::mem::zeroed() };
    if unsafe { libc::sysinfo(&mut info) } == 0 {
        let bytes = (info.totalram as u64).saturating_mul(info.mem_unit as u64);
        return bytes / 1024;
    }
    0
}'''
assert old in s, 'ram_total not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: the memory comes from the kernel when the file cannot be read')
