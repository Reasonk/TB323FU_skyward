p = '/home/feng/skyward-build/crates/skyward/src/services.rs'
s = open(p, encoding='utf-8').read()

old = '''/// A process already running `path`.
pub fn running(path: &str) -> Option<u32> {
    fs::read_dir("/proc").ok()?.flatten().find_map(|e| {
        let pid: u32 = e.file_name().to_str()?.parse().ok()?;
        (fs::read_link(e.path().join("exe")).ok()? == Path::new(path)).then_some(pid)
    })
}'''
new = '''/// A process already running `path`.
///
/// The phone's policy keeps the recovery from reading the executable of a
/// process in another domain, as the phone's own init starts its programs,
/// so the name the process gives itself and the line it was started with
/// are read where that cannot be.
pub fn running(path: &str) -> Option<u32> {
    let base = Path::new(path).file_name()?.to_string_lossy().into_owned();
    // What a process calls itself is cut to fifteen characters.
    let comm: String = base.chars().take(15).collect();
    fs::read_dir("/proc").ok()?.flatten().find_map(|e| {
        let pid: u32 = e.file_name().to_str()?.parse().ok()?;
        let dir = e.path();
        if let Ok(exe) = fs::read_link(dir.join("exe")) {
            if exe == Path::new(path) {
                return Some(pid);
            }
        }
        if let Ok(line) = fs::read_to_string(dir.join("cmdline")) {
            if line.split('\\0').next() == Some(path) {
                return Some(pid);
            }
        }
        if let Ok(name) = fs::read_to_string(dir.join("comm")) {
            if name.trim_end() == comm {
                return Some(pid);
            }
        }
        None
    })
}'''
assert old in s, 'running not found'
s = s.replace(old, new, 1)

# end_left: a process the recovery may not signal is left alone.
old = '''    if unsafe { libc::kill(pid as libc::pid_t, libc::SIGKILL) } != 0 {
        let e = io::Error::last_os_error();
        // It ended between being found and being told to.
        if e.raw_os_error() != Some(libc::ESRCH) {
            return Err(e).with_context(|| format!("end {}, pid {pid}, left by an earlier recovery service", s.path));
        }
    }'''
new = '''    if unsafe { libc::kill(pid as libc::pid_t, libc::SIGKILL) } != 0 {
        let e = io::Error::last_os_error();
        // It ended between being found and being told to.
        if e.raw_os_error() != Some(libc::ESRCH) {
            // A process the recovery's policy keeps it from signalling runs
            // in a domain of its own, as the phone's init starts its own
            // programs: it is waited on rather than started again.
            if matches!(e.raw_os_error(), Some(libc::EPERM) | Some(libc::EACCES)) {
                return Ok(());
            }
            return Err(e).with_context(|| format!("end {}, pid {pid}, left by an earlier recovery service", s.path));
        }
    }'''
assert old in s, 'end_left kill block not found'
s = s.replace(old, new, 1)

# supervise: log a repeated failure once a minute, not once a second.
old = '''        let line = match ended {
            Ok(how) => format!("{}: {how}", s.path),
            Err(e) => format!("{}: {e:#}", s.path),
        };
        let _ = skyward_sys::kmsg(&line);
        if started.elapsed() < RESTART_DELAY {
            thread::sleep(RESTART_DELAY);
        }'''
new = '''        let line = match ended {
            Ok(how) => format!("{}: {how}", s.path),
            Err(e) => format!("{}: {e:#}", s.path),
        };
        // A program that keeps ending the same way is logged once a minute
        // rather than once a round, so that the kernel log keeps what the
        // recovery did.
        if line != last_line || logged.elapsed() >= Duration::from_secs(60) {
            let _ = skyward_sys::kmsg(&line);
            last_line = line;
            logged = Instant::now();
        }
        if started.elapsed() < RESTART_DELAY {
            thread::sleep(RESTART_DELAY);
        }'''
assert old in s, 'supervise log block not found'
s = s.replace(old, new, 1)

old = '''fn supervise(s: &Service, who: &Credentials, given: &Given) -> ! {
    loop {'''
new = '''fn supervise(s: &Service, who: &Credentials, given: &Given) -> ! {
    let mut last_line = String::new();
    let mut logged = Instant::now();
    loop {'''
assert old in s, 'supervise start not found'
s = s.replace(old, new, 1)

open(p, 'w', encoding='utf-8').write(s)

# The memory the recovery may not read of /proc/meminfo.
p = '/home/feng/skyward-build/crates/skyward-info/src/lib.rs'
s = open(p, encoding='utf-8').read()
old = '''        ram_kib: read("/proc/meminfo").ok().and_then(|t| mem_total(&t).ok()).unwrap_or(0),'''
new = '''        ram_kib: ram_total(),'''
assert old in s
s = s.replace(old, new, 1)

old = '''fn mem_total(meminfo: &str) -> Result<u64> {'''
new = '''/// The phone's `MemTotal`, from the file the recovery reads it of: its own
/// policy keeps it from `/proc/meminfo`, so init leaves a copy where the
/// recovery can read it.
fn ram_total() -> u64 {
    for path in ["/skyward/run/meminfo", "/proc/meminfo"] {
        if let Ok(text) = read(path)
            && let Ok(kib) = mem_total(&text)
        {
            return kib;
        }
    }
    0
}

fn mem_total(meminfo: &str) -> Result<u64> {'''
assert old in s
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)

# The device page says the memory is unknown rather than naming 1 GB.
p = '/home/feng/skyward-build/crates/skyward-ui/src/fmt.rs'
s = open(p, encoding='utf-8').read()
old = '''pub fn ram(kib: u64) -> String {
    const SIZES: [f64; 16] = [1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 10.0, 12.0, 16.0, 18.0, 20.0, 24.0, 32.0, 48.0, 64.0];'''
new = '''pub fn ram(kib: u64) -> String {
    // The recovery could not read it: say so rather than name the smallest
    // module there is.
    if kib == 0 {
        return "—".to_string();
    }
    const SIZES: [f64; 16] = [1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 10.0, 12.0, 16.0, 18.0, 20.0, 24.0, 32.0, 48.0, 64.0];'''
assert old in s, 'fmt ram not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: running by name, end_left leaves other domains, rate-limited log, memory fallback and unknown')
