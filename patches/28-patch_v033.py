p = '/home/feng/skyward-build/crates/skyward-sys/src/lib.rs'
s = open(p, encoding='utf-8').read()

old = '''pub fn power(target: Power) -> Result<()> {
    set_prop("sys.powerctl", target.command())
}'''
new = '''pub fn power(target: Power) -> Result<()> {
    set_prop("sys.powerctl", target.command())?;
    // The emergency download mode is the bootloader's to take, and the
    // phone's init may not carry the request to it; the kernel takes the
    // request itself, as init would, when the recovery still runs a few
    // seconds on.
    if target == Power::Edl {
        std::thread::sleep(std::time::Duration::from_secs(5));
        restart_to("edl");
    }
    Ok(())
}

/// Restart through the kernel's own call, which hands `reason` to the
/// bootloader, as init does for the recovery's own requests.
fn restart_to(reason: &str) -> ! {
    const MAGIC1: libc::c_ulong = 0xfee1dead;
    const MAGIC2: libc::c_ulong = 672274793;
    const RESTART2: libc::c_ulong = 0xa1b2c3d4;
    let mut arg = reason.as_bytes().to_vec();
    arg.push(0);
    unsafe {
        libc::sync();
        libc::syscall(libc::SYS_reboot, MAGIC1, MAGIC2, RESTART2, arg.as_ptr());
        let e = std::io::Error::last_os_error();
        let _ = kmsg(&format!("{reason} was refused: {e}"));
        loop {
            std::thread::sleep(std::time::Duration::from_secs(3600));
        }
    }
}'''
assert old in s, 'power function not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: the emergency download mode falls back to the kernel call')
