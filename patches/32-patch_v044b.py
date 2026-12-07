p = '/home/feng/skyward-build/crates/skyward/src/services.rs'
s = open(p, encoding='utf-8').read()

old = '''        match ended {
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
new = '''        if failed {
            fails = fails.saturating_add(1);
            let factor: u32 = 1 << fails.min(6);
            let wait = (RESTART_DELAY * factor).min(Duration::from_secs(60));
            thread::sleep(wait);
        } else {
            fails = 0;
            if started.elapsed() < RESTART_DELAY {
                thread::sleep(RESTART_DELAY);
            }
        }'''
assert old in s
s = s.replace(old, new, 1)

old = '''        let line = match ended {'''
new = '''        let failed = ended.is_err();
        let line = match ended {'''
assert old in s
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: the retry wait grows for a program that cannot be started')
