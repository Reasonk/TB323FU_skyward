p = '/home/feng/skyward-build/crates/skyward/src/input.rs'
s = open(p, encoding='utf-8').read()
old = """            let dev = match std::fs::OpenOptions::new().read(true).open(&path).map(evdev::raw_stream::RawDevice::from_fd) {
                Ok(Ok(dev)) => dev,
                Ok(Err(e)) | Err(e) => {
                    let _ = skyward_sys::kmsg(&format!("input {}: {e}", path.display()));
                    continue;
                }
            };"""
new = """            let dev = match std::fs::OpenOptions::new().read(true).open(&path) {
                Ok(file) => match evdev::raw_stream::RawDevice::from_fd(file.into()) {
                    Ok(dev) => dev,
                    Err(e) => {
                        let _ = skyward_sys::kmsg(&format!("input {}: {e}", path.display()));
                        continue;
                    }
                },
                Err(e) => {
                    let _ = skyward_sys::kmsg(&format!("input {}: {e}", path.display()));
                    continue;
                }
            };"""
assert old in s
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('fixed input open')
