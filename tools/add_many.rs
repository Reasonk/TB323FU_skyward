//! Add many files to a boot image's ramdisk at once, from a list of
//! `ramdisk path`, `local file`, `mode` lines.
use skyward_bootimg::{BootImage, Ramdisk};
use std::path::Path;

fn main() -> anyhow::Result<()> {
    let a: Vec<String> = std::env::args().collect();
    if a.len() != 4 {
        eprintln!("usage: add_many <image> <list> <out>");
        std::process::exit(2);
    }
    let mut img = BootImage::read(Path::new(&a[1]))?;
    let mut rd = Ramdisk::decode(&img.ramdisk)?;
    let mut added = 0;
    for line in std::fs::read_to_string(&a[2])?.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let mut f = line.split('\t');
        let (Some(name), Some(file), Some(mode)) = (f.next(), f.next(), f.next()) else { continue };
        let mode = u32::from_str_radix(mode, 8)?;
        let data = std::fs::read(file)?;
        if rd.find(name).is_some() {
            // The recovery already carries this file; its own copy stays.
            continue;
        }
        rd.add(name, mode, data)?;
        added += 1;
    }
    img.ramdisk = rd.encode()?;
    std::fs::write(&a[3], img.to_bytes()?)?;
    println!("added {added} files to {}", a[3]);
    Ok(())
}
