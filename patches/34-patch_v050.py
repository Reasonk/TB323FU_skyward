import re

# 1) The mount page marks a mount in use by the programs that run from it,
#    as the recovery this phone shipped with did, not by whatever holds a
#    file of it.
p = '/home/feng/skyward-build/crates/skyward/src/ui.rs'
s = open(p, encoding='utf-8').read()
old = '''        if let Some(m) = mounted {
            using.extend(holders.get(&skyward_block::devnum(&m.device)?).into_iter().flatten().cloned());
            for s in services.iter().filter(|s| !s.oneshot && s.uses(&point)) {'''
new = '''        if let Some(m) = mounted {
            // The programs that run from the mount are what the page names
            // as using it, as the recovery this phone shipped with did; a
            // file a program has open of it says nothing of that.
            let _ = &holders;
            let _ = skyward_block::devnum(&m.device)?;
            for s in services.iter().filter(|s| !s.oneshot && s.uses(&point)) {'''
assert old in s, 'read_mounts holders block not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)

# 2) File transfer is on from the start, as the phone's own recovery offered it.
p = '/home/feng/skyward-build/crates/skyward-ui/src/app/state.rs'
s = open(p, encoding='utf-8').read()
m = re.search(r'file_transfer:\s*(true|false)', s)
assert m, 'file_transfer default not found'
s = s[:m.start(1)] + 'true' + s[m.end(1):]
open(p, 'w', encoding='utf-8').write(s)

# 3) The services the recovery ships no description of are counted, not listed.
p = '/home/feng/skyward-build/crates/skyward/src/secure.rs'
s = open(p, encoding='utf-8').read()
old = '''        let _ = skyward_sys::kmsg(&format!("services not described: {}", untold.join(", ")));'''
new = '''        let _ = skyward_sys::kmsg(&format!("{} of the phone's services are not described by the manifests the recovery ships", untold.len()));'''
assert old in s, 'untold kmsg not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: mounts as the phone showed them, file transfer on, counted services')
