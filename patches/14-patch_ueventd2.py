p = '/home/feng/skyward-build/crates/skyward-sys/src/ueventd.rs'
s = open(p, encoding='utf-8').read()

old = """        if let Some(rule) = rules.iter().rev().find(|r| r.matches(&node)) {
            set(&node, rule).with_context(|| format!("give {node} the owner and permissions its phone describes"))?;
            changed += 1;
        }"""
new = """        if let Some(rule) = rules.iter().rev().find(|r| r.matches(&node)) {
            // A node the recovery's policy will not let it hand over keeps
            // the owner the kernel gave it: the phone's own programs that
            // need it cannot open it, and nothing else stops.
            if set(&node, rule).is_err() {
                continue;
            }
            changed += 1;
        }"""
assert old in s
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: a node the recovery cannot hand over is left alone')
