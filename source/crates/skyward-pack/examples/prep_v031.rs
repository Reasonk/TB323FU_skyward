//! Strip only the files the packer replaces from the working image, keeping
//! the phone's own init scripts, modules, programs and descriptions.
use skyward_bootimg::{BootImage, Ramdisk};
use std::path::Path;

const DROP: [&str; 7] = [
    "skyward/system-init",
    "skyward/device.toml",
    "skyward/MiSansVF.ttf",
    "skyward/KirkMono-Regular.ttf",
    "skyward/KirkMono-OFL.txt",
    "system/etc/init/skyward-mtp.rc",
    "skyward/run",
];

fn main() -> anyhow::Result<()> {
    let args: Vec<String> = std::env::args().collect();
    let (src, dst) = (&args[1], &args[2]);
    let mut img = BootImage::read(Path::new(src))?;
    let mut rd = Ramdisk::decode(&img.ramdisk)?;
    let before = rd.entries.len();
    rd.entries.retain(|e| !DROP.contains(&e.name.as_str()));
    println!("{} -> {} entries", before, rd.entries.len());
    img.ramdisk = rd.encode()?;
    std::fs::write(dst, img.to_bytes()?)?;
    println!("wrote {dst}");
    Ok(())
}
