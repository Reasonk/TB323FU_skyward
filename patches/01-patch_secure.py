import re, sys

p = '/home/feng/skyward-build/crates/skyward-programs/src/secure.rs'
s = open(p, encoding='utf-8').read()
orig = s

# 1. Add Through::Nothing
old_enum = """enum Through {
    /// Android's secure element service.
    ElementService,
    /// A service of the secure element's maker's own, by its interface.
    Own(&'static str),
}"""
new_enum = """enum Through {
    /// Android's secure element service.
    ElementService,
    /// A service of the secure element's maker's own, by its interface.
    Own(&'static str),
    /// Nothing but the programs the configuration starts: the weaver talks
    /// to the secure world itself, through the driver the phone's own
    /// programs leave running.
    Nothing,
}"""
assert old_enum in s, 'enum not found'
s = s.replace(old_enum, new_enum, 1)

# 2. WEAVERS entry
old_w = """const WEAVERS: [(&str, Through, Option<Driver>); 3] = [
    (".thales", Through::ElementService, None),
    (".nxp-qti", Through::ElementService, Some(NXP_CONTROLLER)),
    ("weaver-service", Through::Own("vendor.goodix.hardware.secure_element_aidl.IGdxEse"), None),
];"""
new_w = """const WEAVERS: [(&str, Through, Option<Driver>); 4] = [
    (".thales", Through::ElementService, None),
    (".nxp-qti", Through::ElementService, Some(NXP_CONTROLLER)),
    // Qualcomm's SPU weaver: it reaches the secure world through spcom and
    // the SPU's own daemons, which the device configuration starts before
    // the programs that use the phone's keys.
    ("weaver-service-spu-qti", Through::Nothing, None),
    ("weaver-service", Through::Own("vendor.goodix.hardware.secure_element_aidl.IGdxEse"), None),
];"""
assert old_w in s, 'weavers not found'
s = s.replace(old_w, new_w, 1)

# 3. match arm
old_m = """        Through::ElementService => {"""
new_m = """        Through::Nothing => {}
        Through::ElementService => {"""
assert s.count(old_m) == 1, 'match arm not found'
s = s.replace(old_m, new_m, 1)

open(p, 'w', encoding='utf-8').write(s)
print('patched', len(orig), '->', len(s))
print('Through::Nothing occurrences:', s.count('Through::Nothing'))
