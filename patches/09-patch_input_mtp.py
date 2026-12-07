import re

# 1. MTP switch failure: put adb back
p = '/home/feng/skyward-build/crates/skyward/src/ui.rs'
s = open(p, encoding='utf-8').read()
old = 'skyward_sys::kmsg(&format!("the port did not take file transfer: {e:#}"))?;'
new = ('skyward_sys::kmsg(&format!("the port did not take file transfer: {e:#}"))?;\n'
       '            // The switch left the port on "none"; put adb back, so the\n'
       '            // recovery is still reached from a computer.\n'
       '            let _ = skyward_sys::set_prop("sys.usb.config", "adb");')
assert s.count(old) == 2, s.count(old)
s = s.replace(old, new)
open(p, 'w', encoding='utf-8').write(s)
print('patched ui: adb back after a failed file-transfer switch')

# 2. input devices opened read-only
p = '/home/feng/skyward-build/crates/skyward/src/input.rs'
s = open(p, encoding='utf-8').read()
old = """    fn scan(&mut self) -> Result<()> {
        for (path, dev) in evdev::raw_stream::enumerate() {
            if !self.seen.insert(path.clone()) {
                continue;
            }"""
new = """    fn scan(&mut self) -> Result<()> {
        // The phone's policy lets the recovery read its input devices but
        // not write them, and evdev's own enumeration opens them for both.
        let mut paths: Vec<PathBuf> = match std::fs::read_dir("/dev/input") {
            Ok(dir) => dir.flatten().map(|e| e.path()).collect(),
            Err(e) => {
                let _ = skyward_sys::kmsg(&format!("no /dev/input: {e}"));
                return Ok(());
            }
        };
        paths.retain(|p| p.file_name().is_some_and(|n| n.to_string_lossy().starts_with("event")));
        paths.sort();
        for path in paths {
            if !self.seen.insert(path.clone()) {
                continue;
            }
            let dev = match std::fs::OpenOptions::new().read(true).open(&path).map(evdev::raw_stream::RawDevice::from_fd) {
                Ok(Ok(dev)) => dev,
                Ok(Err(e)) | Err(e) => {
                    let _ = skyward_sys::kmsg(&format!("input {}: {e}", path.display()));
                    continue;
                }
            };"""
assert old in s, 'scan start not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched input: devices are opened read-only')
