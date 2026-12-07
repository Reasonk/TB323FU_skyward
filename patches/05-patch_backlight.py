import re

p = '/home/feng/skyward-build/crates/skyward/src/ui.rs'
s = open(p, encoding='utf-8').read()

old = """fn normal_max(max: u32) -> Result<u32> {
    let param = \"/sys/module/msm_drm/parameters/dsi_display0\";"""
new = """fn normal_max(max: u32) -> Result<u32> {
    match normal_max_from_dt(max) {
        Ok(level) => Ok(level),
        Err(e) => {
            // The phone's policy does not let the recovery read the panel's
            // node in the device tree; the whole backlight range is used
            // instead, which is the panel's normal maximum on this phone.
            let _ = skyward_sys::kmsg(&format!(\"backlight: {e:#}; the whole range is used\"));
            Ok(max)
        }
    }
}

fn normal_max_from_dt(max: u32) -> Result<u32> {
    let param = \"/sys/module/msm_drm/parameters/dsi_display0\";"""
assert old in s, 'normal_max not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched normal_max fallback')
