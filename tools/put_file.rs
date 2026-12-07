//! Replace one file in a boot image's ramdisk with a local file.
use skyward_bootimg::{BootImage, Ramdisk};
use std::path::Path;

fn main() -> anyhow::Result<()> {
    let a: Vec<String> = std::env::args().collect();
    if a.len() != 5 {
        eprintln!("usage: put_file <image> <ramdisk path> <local file> <out>");
        std::process::exit(2);
    }
    let mut img = BootImage::read(Path::new(&a[1]))?;
    let mut rd = Ramdisk::decode(&img.ramdisk)?;
    anyhow::ensure!(rd.find(&a[2]).is_some(), "{} is not in the ramdisk", a[2]);
    rd.replace(&a[2], std::fs::read(&a[3])?)?;
    img.ramdisk = rd.encode()?;
    std::fs::write(&a[4], img.to_bytes()?)?;
    println!("put {} from {}", a[2], a[3]);
    Ok(())
}
