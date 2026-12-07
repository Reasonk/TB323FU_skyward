p = '/home/feng/skyward-build/crates/skyward-sys/src/usb.rs'
s = open(p, encoding='utf-8').read()

old = '''pub fn set(config: &str, timeout: Duration) -> Result<()> {
    set_prop("sys.usb.config", config)?;'''
new = '''pub fn set(config: &str, timeout: Duration) -> Result<()> {
    // The recovery's own script starts adbd for file transfer only while the
    // port is not disabled, and the phone's init leaves that unset.
    let _ = set_prop("sys.usb.config_disable", "0");
    set_prop("sys.usb.config", config)?;'''
assert old in s, 'usb set not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: the port is not disabled before its configuration is asked for')
