p = '/home/feng/skyward-build/crates/skyward/src/main.rs'
s = open(p, encoding='utf-8').read()

old = '    std::fs::write(FIRMWARE_FALLBACK, "1").with_context(|| format!("write 1 to {FIRMWARE_FALLBACK}"))?;'
new = ('    // The driver loader falls back to ueventd\'s firmware folders, which the\n'
       '    // phone\'s policy may not let the recovery ask for; the drivers that\n'
       '    // look in the folders themselves still find their files.\n'
       '    if let Err(e) = std::fs::write(FIRMWARE_FALLBACK, "1") {\n'
       '        let _ = skyward_sys::kmsg(&format!("firmware fallback: {e}"));\n'
       '    }')
assert old in s, 'firmware fallback write not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: firmware fallback write is best-effort')
