p = '/home/feng/skyward-build/crates/skyward/src/services.rs'
s = open(p, encoding='utf-8').read()

# imports
old = 'use std::collections::{BTreeSet, HashMap};'
new = 'use std::collections::{BTreeSet, HashMap, HashSet};\nuse std::sync::{Mutex, OnceLock};'
assert old in s
s = s.replace(old, new, 1)

# the record of programs the recovery cannot start
old = '''/// A program that ends sooner than this after starting waits this long
/// before it is started again.
const RESTART_DELAY: Duration = Duration::from_secs(1);'''
new = '''/// A program that ends sooner than this after starting waits this long
/// before it is started again.
const RESTART_DELAY: Duration = Duration::from_secs(1);

/// The programs the recovery's own policy will not let it start, as the
/// phone's init starts them in domains of its own. They are waited on for
/// nothing: what the phone runs is what the recovery talks to.
static UNSTARTABLE: OnceLock<Mutex<HashSet<String>>> = OnceLock::new();

fn unstartable() -> &'static Mutex<HashSet<String>> {
    UNSTARTABLE.get_or_init(|| Mutex::new(HashSet::new()))
}'''
assert old in s
s = s.replace(old, new, 1)

# ready(): a program that cannot be started is not waited for
old = '''fn ready(s: &Service) -> Result<()> {
    let waited_on = match (&s.ready_property, &s.ready_service, &s.ready_hardware_service) {'''
new = '''fn ready(s: &Service) -> Result<()> {
    if unstartable().lock().expect("nothing panics while the programs are recorded").contains(&s.path) {
        return Ok(());
    }
    let waited_on = match (&s.ready_property, &s.ready_service, &s.ready_hardware_service) {'''
assert old in s
s = s.replace(old, new, 1)

old = '''    let until = Instant::now() + READY_TIMEOUT;
    loop {
        if let Some(name) = &s.ready_property'''
new = '''    let until = Instant::now() + READY_TIMEOUT;
    loop {
        if unstartable().lock().expect("nothing panics while the programs are recorded").contains(&s.path) {
            return Ok(());
        }
        if let Some(name) = &s.ready_property'''
assert old in s
s = s.replace(old, new, 1)

# supervise(): record what could not be started
old = '''        let failed = ended.is_err();'''
new = '''        let failed = ended.is_err();
        {
            let mut set = unstartable().lock().expect("nothing panics while the programs are recorded");
            if failed {
                set.insert(s.path.clone());
            } else {
                set.remove(&s.path);
            }
        }'''
assert old in s
s = s.replace(old, new, 1)

open(p, 'w', encoding='utf-8').write(s)
print('patched: a program the recovery cannot start is not waited for')
