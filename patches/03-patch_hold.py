import re

p = '/home/feng/skyward-build/crates/skyward/src/main.rs'
s = open(p, encoding='utf-8').read()

old = """    run().inspect_err(|e| {
        let _ = skyward_sys::kmsg(&format!("recovery failed: {e:#}"));
    })"""
new = """    match run() {
        Ok(()) => Ok(()),
        Err(e) => {
            let _ = skyward_sys::kmsg(&format!("recovery failed: {e:#}"));
            // Debug build: keep the process (and adb, which is up by now)
            // alive so the failure can be read over adb instead of the
            // service being restarted over and over.
            loop {
                std::thread::sleep(std::time::Duration::from_secs(3600));
            }
        }
    }"""
assert old in s, 'recovery error handling not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched recovery() to hold on error')
