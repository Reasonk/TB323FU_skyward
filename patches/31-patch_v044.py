p = '/home/feng/skyward-build/crates/skyward/src/services.rs'
s = open(p, encoding='utf-8').read()

old = '''        if started.elapsed() < RESTART_DELAY {
            thread::sleep(RESTART_DELAY);
        }'''
new = '''        // A program that cannot be started, as the phone's policy keeps the
        // recovery from running it, is tried again less and less often, so
        // that it neither fills the kernel log nor takes the processor from
        // the pages.
        match ended {
            Ok(_) => {
                fails = 0;
                if started.elapsed() < RESTART_DELAY {
                    thread::sleep(RESTART_DELAY);
                }
            }
            Err(_) => {
                fails = fails.saturating_add(1);
                let wait = RESTART_DELAY.saturating_mul(1 << fails.min(6)).min(Duration::from_secs(60));
                thread::sleep(wait);
            }
        }'''
assert old in s, 'supervise sleep block not found'
s = s.replace(old, new, 1)

old = '''    let mut last_line = String::new();
    let mut logged = Instant::now();'''
new = '''    let mut last_line = String::new();
    let mut logged = Instant::now();
    let mut fails: u32 = 0;'''
assert old in s
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: a program that cannot be started is retried with a growing wait')
