//! Add one file to a boot image's ramdisk and write the image out without
//! its AVB footer.
use skyward_bootimg::{BootImage, Ramdisk};
use std::path::Path;

fn main() -> anyhow::Result<()> {
    let a: Vec<String> = std::env::args().collect();
    if a.len() != 6 {
        eprintln!("usage: add_file <image> <ramdisk path> <local file> <mode octal> <out>");
        std::process::exit(2);
    }
    let (src, name, file, mode, out) = (&a[1], &a[2], &a[3], &a[4], &a[5]);
    let mode = u32::from_str_radix(mode, 8)?;
    let mut img = BootImage::read(Path::new(src))?;
    let mut rd = Ramdisk::decode(&img.ramdisk)?;
    let data = std::fs::read(file)?;
    rd.add(name, mode, data)?;
    img.ramdisk = rd.encode()?;
    std::fs::write(out, img.to_bytes()?)?;
    println!("added {name} ({mode:o}) to {out}");
    Ok(())
}
