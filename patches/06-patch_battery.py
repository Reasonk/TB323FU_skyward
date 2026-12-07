import re

p = '/home/feng/skyward-build/crates/skyward-info/src/lib.rs'
s = open(p, encoding='utf-8').read()

old = 'pub fn collect(cfg: &DeviceConfig) -> Result<DeviceInfo> {\n    collect_with(cfg, battery_now()?)\n}'
new = 'pub fn collect(cfg: &DeviceConfig) -> Result<DeviceInfo> {\n    // A phone whose policy keeps the recovery from reading its power supplies\n    // still shows its details, without the battery.\n    collect_with(cfg, battery_now().unwrap_or(None))\n}'
assert old in s, 'collect not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched battery fallback')
