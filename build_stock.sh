#!/usr/bin/env bash
# Build a recovery image on top of the phone's own Lenovo stock recovery
# (ZUXOS 2.5.10.055), with the device data in payload/ put in.
#
#   ./build_stock.sh <version> <stock recovery.img>
#
# The stock image's rollback index is 1; the result is signed with it.
set -e
V=${1:?usage: build_stock.sh <version> <stock recovery.img>}
STOCK=${2:?usage: build_stock.sh <version> <stock recovery.img>}
HERE=$(cd "$(dirname "$0")" && pwd)
SOURCE=${SOURCE_DIR:-$HERE/source}
PAYLOAD=$HERE/payload
OUT=${OUT_DIR:-$HERE/out}
mkdir -p "$OUT"

export PATH="$HOME/.cargo/bin:$PATH"
export CARGO_HOME=${CARGO_HOME:-$HOME/.cargo}
: "${ANDROID_NDK_HOME:?set ANDROID_NDK_HOME to the NDK (r27d)}"
export ANDROID_NDK_ROOT=$ANDROID_NDK_HOME

cd "$SOURCE"
echo "== build skyward =="
cargo ndk -t arm64-v8a --platform 30 build --release -p skyward
echo "== build system-init (static) =="
RUSTFLAGS="-C target-feature=+crt-static" cargo ndk -t arm64-v8a --platform 30 build --release -p skyward-system-init --target-dir target/system-init
echo "== build the packer and the tools =="
cargo build --release -p skyward-pack
cargo build --release -p skyward-pack --example add_file
cargo build --release -p skyward-pack --example put_file

echo "== the stock image, with the phone's own data put in =="
cp -f "$STOCK" "$OUT/$V-work.img"
while read -r f; do
  [ -n "$f" ] || continue
  ./target/release/examples/add_file "$OUT/$V-work.img" "$f" "$PAYLOAD/$f" 644 "$OUT/$V-next.img"
  mv -f "$OUT/$V-next.img" "$OUT/$V-work.img"
done < "$PAYLOAD/new-files.txt"
./target/release/examples/add_file "$OUT/$V-work.img" "vendor/firmware_mnt/.keep" "$PAYLOAD/vendor-firmware-mnt.keep" 644 "$OUT/$V-next.img"
mv -f "$OUT/$V-next.img" "$OUT/$V-work.img"
while read -r f; do
  [ -n "$f" ] || continue
  ./target/release/examples/put_file "$OUT/$V-work.img" "$f" "$PAYLOAD/$f" "$OUT/$V-next.img"
  mv -f "$OUT/$V-next.img" "$OUT/$V-work.img"
done < "$PAYLOAD/replace-files.txt"
cp -f "$OUT/$V-work.img" "$OUT/$V-base.img"
python3 "$HERE/tools/avbtool.py" add_hash_footer --image "$OUT/$V-base.img" \
  --partition_name recovery --partition_size 104857600 --algorithm NONE --rollback_index 1 >/dev/null

echo "== pack =="
./target/release/skyward-pack recovery \
  --stock "$OUT/$V-base.img" \
  --binary target/aarch64-linux-android/release/skyward \
  --system-init target/system-init/aarch64-linux-android/release/system-init \
  --config "$HERE/config/baldur.toml" \
  --font resources/fonts/MiSansVF.ttf \
  --mono resources/fonts/KirkMono-Regular.ttf \
  --mono-license resources/fonts/KirkMono-OFL.txt \
  --out "$OUT/$V-packed.img"
./target/release/examples/put_file "$OUT/$V-packed.img" system/etc/init/skyward-mtp.rc "$HERE/config/skyward-mtp.rc" "$OUT/$V-put.img"

echo "== sign =="
python3 - "$OUT/$V-put.img" "$OUT/recovery-$V.img" <<'PY'
import struct, sys
src, dst = sys.argv[1], sys.argv[2]
d = open(src, 'rb').read()
if d[-64:-60] == b'AVBf':
    orig, off, ln = struct.unpack('>QQQ', d[-52:-28])
    d = d[:orig]
open(dst, 'wb').write(d)
PY
python3 "$HERE/tools/avbtool.py" add_hash_footer \
  --image "$OUT/recovery-$V.img" --partition_name recovery --partition_size 104857600 \
  --key "$HERE/tools/testkey.pem" --algorithm SHA256_RSA4096 \
  --rollback_index 1 --rollback_index_location 0 \
  --salt 1c9b7fc4297ea5e7defc4b21cbe88db3b6b38c9ebfbd0b795ebe25bbad84dab5 >/dev/null
sha256sum "$OUT/recovery-$V.img"
