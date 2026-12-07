p = '/home/feng/skyward-build/crates/skyward/src/secure.rs'
s = open(p, encoding='utf-8').read()

old = """    for name in wanted {
        if !skyward_binder::service::declared(&binder, name).with_context(|| format!("ask the service directory whether it knows {name} described"))? {
            unknown = true;
            break;
        }
    }"""
new = """    for name in wanted {
        // A service the recovery's policy keeps it from asking about is
        // left to register on its own.
        match skyward_binder::service::declared(&binder, name) {
            Ok(true) => {}
            Ok(false) => {
                unknown = true;
                break;
            }
            Err(_) => {}
        }
    }"""
assert old in s, 'declared loop not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: a service that cannot be asked about is passed over')
