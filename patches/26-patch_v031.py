p = '/home/feng/skyward-build/crates/skyward/src/main.rs'
s = open(p, encoding='utf-8').read()

# 1) The phone's own init scripts start its secure world when these are set.
anchor = """    if !cfg.owners.is_empty() {
        let handed = hand_over(&cfg.owners)?;"""
props = """    // The phone's own init scripts bring its secure world up when these are
    // set, as they did for the recovery this image was built for: the
    // programs run in their own stock domains, and the recovery talks to
    // them over binder.
    for (name, value) in [
        ("sys.skyward.baldur.keymint", "1"),
        ("sys.skyward.baldur.spss_storage", "1"),
        ("sys.skyward.baldur.spss_probe", "1"),
        ("sys.skyward.baldur.weaver_config", "1"),
    ] {
        match skyward_sys::set_prop(name, value) {
            Ok(()) => {
                let _ = skyward_sys::kmsg(&format!("{name} is {value}, as the phone's own init script sets it"));
            }
            Err(e) => {
                let _ = skyward_sys::kmsg(&format!("{name} was not set: {e:#}"));
            }
        }
        std::thread::sleep(std::time::Duration::from_millis(900));
    }
""" + anchor
assert anchor in s, 'owners anchor not found'
s = s.replace(anchor, props, 1)

# 2) The hardware directory, the descriptions and the programs are best-effort.
old = '        secure::prepare_hardware_directory(&hardware)?;'
new = """        if let Err(e) = secure::prepare_hardware_directory(&hardware) {
            let _ = skyward_sys::kmsg(&format!("the hardware service directory: {e:#}"));
        }"""
assert old in s
s = s.replace(old, new, 1)

old = """        secure::publish_descriptions(&told)?;
        skyward_sys::kmsg(&format!("the service directory is told of {} of the phone's own services", told.len()))?;"""
new = """        match secure::publish_descriptions(&told) {
            Ok(()) => {
                let _ = skyward_sys::kmsg(&format!("the service directory is told of {} of the phone's own services", told.len()));
            }
            Err(e) => {
                let _ = skyward_sys::kmsg(&format!("the descriptions were not published: {e:#}"));
            }
        }"""
assert old in s
s = s.replace(old, new, 1)

old = '    services::start(&services, libraries.as_deref())?;\n    let steps = found.context("make out from the phone\'s partitions how its keys are used")?;'
new = """    if let Err(e) = services::start(&services, libraries.as_deref()) {
        let _ = skyward_sys::kmsg(&format!("the configuration's programs: {e:#}"));
    }
    let steps = match found.context("make out from the phone's partitions how its keys are used") {
        Ok(steps) => steps,
        Err(e) => {
            let _ = skyward_sys::kmsg(&format!("the phone's keys are not described: {e:#}"));
            return Ok(());
        }
    };"""
assert old in s, 'services/steps block not found'
s = s.replace(old, new, 1)

old = '    keys::start(&steps, &module_folders(cfg)?)?;'
new = """    match module_folders(cfg) {
        Ok(folders) => {
            if let Err(e) = keys::start(&steps, &folders) {
                let _ = skyward_sys::kmsg(&format!("the phone's key programs: {e:#}"));
            }
        }
        Err(e) => {
            let _ = skyward_sys::kmsg(&format!("the key programs' folders: {e:#}"));
        }
    }"""
assert old in s
s = s.replace(old, new, 1)

open(p, 'w', encoding='utf-8').write(s)
print('patched: the phone\'s own init starts the secure world; the rest is best-effort')
