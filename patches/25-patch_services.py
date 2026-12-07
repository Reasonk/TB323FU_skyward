p = '/home/feng/skyward-build/crates/skyward/src/main.rs'
s = open(p, encoding='utf-8').read()
old = '    services::start(&services, libraries.as_deref())?;'
new = ('    // A program of the configuration that the recovery\'s policy will not\n'
       '    // let it run is logged and gone on from; the keys do not wait for it.\n'
       '    if let Err(e) = services::start(&services, libraries.as_deref()) {\n'
       '        let _ = skyward_sys::kmsg(&format!("the configuration\'s programs: {e:#}"));\n'
       '    }')
assert old in s
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: the configuration programs are best-effort')
