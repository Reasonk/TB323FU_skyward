p = '/home/feng/skyward-build/crates/skyward/src/ui.rs'
s = open(p, encoding='utf-8').read()

old = '''        let mut surface = KmsSurface::open("/dev/dri/card0")?;'''
new = '''        // The panel's driver may probe after the recovery service starts, as
        // a driver does that takes its chip up late; the pages wait for the
        // node rather than the phone going black.
        let _ = skyward_sys::wait_file(std::path::Path::new("/dev/dri/card0"), std::time::Duration::from_secs(20));
        let mut surface = KmsSurface::open("/dev/dri/card0")?;'''
assert old in s, 'KmsSurface::open not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: the pages wait for the panel node')
