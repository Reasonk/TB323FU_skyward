//! Strip a previous Skyward build's files and the stock descriptions from
//! an image's ramdisk, and write the boot image out without its AVB footer.
use skyward_bootimg::{BootImage, Ramdisk};
use std::path::Path;

fn main() -> anyhow::Result<()> {
    let args: Vec<String> = std::env::args().collect();
    let (src, dst) = (&args[1], &args[2]);
    let mut img = BootImage::read(Path::new(src))?;
    let mut rd = Ramdisk::decode(&img.ramdisk)?;
    let before = rd.entries.len();
    rd.entries.retain(|e| {
        let n = e.name.as_str();
        !(n.starts_with("skyward/")
            || (n.starts_with("system/etc/init/skyward") && n != "system/etc/init/skyward-runtime.rc")
            || n.starts_with("system/etc/vintf/manifest/")
            || n == "system/etc/vintf/manifest.xml"
            || n.starts_with("lib/modules/skyward-baldur/")
            || matches!(
                n,
                "system/bin/logd"
                    | "system/bin/logcat"
                    | "system/lib64/libcap.so"
                    | "system/lib64/libsysutils.so"
                    | "system/bin/7za"
                    | "system/bin/avbctl"
                    | "system/bin/resetprop"
                    | "system/bin/zstd"
                    | "system/bin/unzip"
            ))
    });
    println!("{} -> {} entries", before, rd.entries.len());
    img.ramdisk = rd.encode()?;
    std::fs::write(dst, img.to_bytes()?)?;
    println!("wrote {dst}");
    Ok(())
}
