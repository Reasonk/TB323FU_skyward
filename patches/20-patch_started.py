p = '/home/feng/skyward-build/crates/skyward-programs/src/phone.rs'
s = open(p, encoding='utf-8').read()

old = """    pub fn started_from(&self, path: &str) -> String {
        match self.within(path) {
            Some((partition, within)) => partition.mounted.join(within).to_string_lossy().into_owned(),
            None => path.to_string(),
        }
    }"""
new = """    pub fn started_from(&self, path: &str) -> String {
        let started = match self.within(path) {
            Some((partition, within)) => partition.mounted.join(within).to_string_lossy().into_owned(),
            None => path.to_string(),
        };
        // The recovery carries its own copy of the phone's programs in its
        // ramdisk, where its policy lets it run them; where it does, that is
        // the one it runs.
        if let Some(rest) = started.strip_prefix("/vendor/") {
            let twin = format!("/system/{rest}");
            if Path::new(&twin).exists() {
                return twin;
            }
        }
        started
    }"""
assert old in s, 'started_from not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: programs run from the ramdisk copy where there is one')
