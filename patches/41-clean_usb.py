p = '/home/feng/skyward-build/crates/skyward-sys/src/usb.rs'
s = open(p, encoding='utf-8').read()
old = '''    // The recovery's own script starts adbd for file transfer only while the
    // port is not disabled, and the phone's init leaves that unset.
    let _ = set_prop("sys.usb.config_disable", "0");
'''
if old in s:
    s = s.replace(old, '', 1)
    open(p, 'w', encoding='utf-8').write(s)
    print('removed the config_disable workaround')
else:
    print('already clean')
