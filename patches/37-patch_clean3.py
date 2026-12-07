p = '/home/feng/skyward-build/crates/skyward/src/main.rs'
s = open(p, encoding='utf-8').read()

old = '''    // The phone's own init scripts bring its secure world up when these are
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
    }'''
new = '''    // The phone's own init scripts bring its secure world up in stages, as
    // the recovery this image was built for did: the key service first, then
    // the storage the SPSS keeps its keys on, then its two services, and then
    // the weaver that answers for the screen lock. Each stage is waited for
    // before the next is asked of the phone.
    let stage = |name: &str, value: &str, service: Option<&str>| {
        match skyward_sys::set_prop(name, value) {
            Ok(()) => {
                let _ = skyward_sys::kmsg(&format!("{name} is {value}, as the phone's own init script sets it"));
            }
            Err(e) => {
                let _ = skyward_sys::kmsg(&format!("{name} was not set: {e:#}"));
            }
        }
        match service {
            Some(service) => {
                let property = format!("init.svc.{service}");
                let until = std::time::Instant::now() + std::time::Duration::from_secs(10);
                while std::time::Instant::now() < until && skyward_sys::prop(&property).as_deref() != Some("running") {
                    std::thread::sleep(std::time::Duration::from_millis(100));
                }
            }
            None => std::thread::sleep(std::time::Duration::from_millis(900)),
        }
    };
    stage("sys.skyward.baldur.keymint", "1", Some("vendor.keymint"));
    stage("sys.skyward.baldur.spss_storage", "1", None);
    stage("sys.skyward.baldur.spss_probe", "1", Some("vendor.spdaemon"));
    stage("sys.skyward.baldur.weaver_config", "1", Some("vendor.spu_weaver"));'''
assert old in s, 'props loop not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('staged SPSS probe instead of four properties at once')
