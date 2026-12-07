//! Replace a literal string in one ramdisk file of a boot image.
use skyward_bootimg::{BootImage, Ramdisk};
use std::path::Path;

fn main() -> anyhow::Result<()> {
    let a: Vec<String> = std::env::args().collect();
    if a.len() != 7 {
        eprintln!("usage: edit_file <image> <ramdisk path> <from> <to> <out> <marker>");
        std::process::exit(2);
    }
    let (src, name, from, to, out) = (&a[1], &a[2], &a[3], &a[4], &a[5]);
    let mut img = BootImage::read(Path::new(src))?;
    let mut rd = Ramdisk::decode(&img.ramdisk)?;
    let entry = rd.find(name).ok_or_else(|| anyhow::anyhow!("{name} is not in the ramdisk"))?;
    let text = String::from_utf8(entry.data.clone())?;
    anyhow::ensure!(text.contains(from.as_str()), "{name} does not hold {from:?}");
    let edited = text.replace(from.as_str(), to.as_str());
    println!("{} -> {}", from, to);
    rd.replace(name, edited.into_bytes())?;
    img.ramdisk = rd.encode()?;
    std::fs::write(out, img.to_bytes()?)?;
    println!("wrote {out} ({})", a[6]);
    Ok(())
}
