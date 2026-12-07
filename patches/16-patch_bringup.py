p = '/home/feng/skyward-build/crates/skyward/src/main.rs'
s = open(p, encoding='utf-8').read()

old = """    if let Some(firmware) = &cfg.firmware {
        mount_firmware(&firmware.partition)?;
    }
    for name in &cfg.partitions.mounted {
        let at = skyward_block::fstab::mount(name)?;
        skyward_sys::kmsg(&format!("{name} is mounted on {}", at.display()))?;
    }
    for path in load_modules(cfg, &cfg.modules.load)? {
        skyward_sys::kmsg(&format!("loaded {}", path.display()))?;
    }"""
new = """    // Each of these is logged and gone on from: a recovery whose policy
    // will not let it mount a partition or load a driver still shows its
    // pages, and what the phone's keys need is reported where it is used.
    if let Some(firmware) = &cfg.firmware {
        match mount_firmware(&firmware.partition) {
            Ok(()) => {}
            Err(e) => {
                let _ = skyward_sys::kmsg(&format!("firmware not mounted: {e:#}"));
            }
        }
    }
    for name in &cfg.partitions.mounted {
        match skyward_block::fstab::mount(name) {
            Ok(at) => {
                let _ = skyward_sys::kmsg(&format!("{name} is mounted on {}", at.display()));
            }
            Err(e) => {
                let _ = skyward_sys::kmsg(&format!("{name} not mounted: {e:#}"));
            }
        }
    }
    match load_modules(cfg, &cfg.modules.load) {
        Ok(paths) => {
            for path in paths {
                let _ = skyward_sys::kmsg(&format!("loaded {}", path.display()));
            }
        }
        Err(e) => {
            let _ = skyward_sys::kmsg(&format!("modules not loaded: {e:#}"));
        }
    }"""
assert old in s, 'bring_up mounts block not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: firmware, mounted partitions and modules are best-effort')
