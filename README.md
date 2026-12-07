# Skyward 0.5.2 移植 —— Lenovo Y700 五代（TB323FU / baldur）

**只基于官方底包构建**：用你自己机器上的官方 **ZUXOS 2.5.10.055** `recovery.img`，
注入本包的设备数据（`payload/`），打包并签名，得到可用的 skyward 0.5.2 recovery。

- 已验证产物：`recovery-v070.img`
  SHA256 `0056c86693591fa688f4318bc860bebd690ca4a0718f08cab2127010579edf2a`
- 真机验证：启动、解密 data、MTP、振动、息屏/唤醒、设置持久化、挂载页 全部正常。

---

## 1. 目录

```
skyward-baldur-port/
├── README.md            本文件
├── build_stock.sh       唯一构建入口：官方底包 + payload → 打包 → testkey 签名
├── apply_patches.py     把 patches/ 应用到任意 skyward 源码树（升级上游时用）
├── source/              已打好补丁的 skyward 0.5.2 源码（不含 target，可直接构建）
├── patches/             41 个按顺序编号的补丁 + 索引 README
├── config/
│   ├── baldur.toml      设备配置（屏幕/背光/马达/模块/备份）
│   └── skyward-mtp.rc   文件传输规则（原版，不含 sys.usb.config_disable 条件）
├── payload/             从可工作的 0.3.1 recovery 提取的设备数据（约 3 MB）
│   ├── sepolicy                    补丁 SELinux 策略
│   ├── plat_*_contexts / vendor_*_contexts / system_ext_*_contexts
│   ├── system/etc/init/hw/init.rc  含 recovery 服务的诊断环境变量
│   ├── system/etc/ueventd.rc
│   ├── system/etc/init/skyward-baldur-*.rc、skyward-runtime.rc
│   ├── system/etc/vintf/manifest/skyward-baldur-*.xml
│   ├── lib/modules/skyward-baldur/*.ko（8 个）
│   ├── lib/firmware/*（触摸/马达固件）
│   ├── new-files.txt        新增文件清单
│   └── replace-files.txt    替换文件清单
├── tools/
│   ├── prep_v031.rs put_file.rs add_many.rs edit_file.rs strip_skyward.rs
│   └── avbtool.py testkey.pem testkey.avbpubkey
└── data/
    ├── base-image-sha256.txt      官方底包 SHA256
    ├── sepolicy-md5.txt           payload sepolicy 的 MD5
    ├── deep-blank-hang.log        深度关屏卡死的实测证据
    └── release-v070-sha256.txt    已验证镜像的 SHA256
```

---

## 2. 前置条件

- Linux / WSL2
- Rust **1.100.0**（`source/rust-toolchain.toml` 已锁）
- `cargo-ndk` 4.1.2
- Android NDK **r27d**（导出 `ANDROID_NDK_HOME`）
- 官方底包：ZUXOS **2.5.10.055** 的 `recovery.img`
  SHA256 `adcfd587b5ce2b7b5d15035e07bf5a42e9730d59837cdda4665778cb4843b73c`（100 MB）

---

## 3. 构建

```bash
export ANDROID_NDK_HOME=/path/to/android-ndk-r27d
cd skyward-baldur-port
./build_stock.sh v070 /path/to/ZUXOS_2.5.10.055/recovery.img
```

流程：

1. `cargo ndk` 编译 `skyward` 与静态的 `skyward-system-init`；
2. 编译打包工具与 `add_file` / `put_file`；
3. 复制官方底包，按 `payload/new-files.txt` 新增、按 `payload/replace-files.txt` 替换；
4. 补 `vendor/firmware_mnt/.keep` 占位目录（让 init 能挂载 modem 分区）；
5. 加 NONE footer（rollback index 1）→ `skyward-pack recovery` 打包；
6. 换回原版 `skyward-mtp.rc`；
7. 截断并用 **AOSP testkey** 签名：`SHA256_RSA4096`、`RI=1`、`RI location 0`、partition size `104857600`。

产物：`out/recovery-<version>.img`

---

## 4. 上游发新版时

```bash
git clone --depth 1 --branch v0.6.0 https://github.com/kirklin/skyward source-new
python3 apply_patches.py source-new
SOURCE_DIR=$PWD/source-new ./build_stock.sh v080 /path/to/stock/recovery.img
```

补丁脚本是“断言 + 替换”：上游改了对应代码会报错并指出位置，按 `patches/README.md` 的语义手工落实。

---

## 5. 已包含的修复（语义）

### 密钥 / 解密

1. **SPU weaver 支持**：`WEAVERS` 增加 `weaver-service-spu-qti`（`Through::Nothing`）。
2. **分阶段 SPSS 探测**：`sys.skyward.baldur.keymint` → 等 `init.svc.vendor.keymint` → `spss_storage` → `spss_probe`（等 spdaemon）→ `weaver_config`（等 spu_weaver）。HAL 由 init 以 vendor 域启动，skyward 走 binder。
3. **VINTF 发布失败不致命**（写 `phone.xml` 被拒时只记数量）。
4. **服务启动/就绪容错**：起不来的程序不再等 20 秒；失败重试 1s→60s 退避。

### 显示 / 电源 / 输入

5. **息屏不深度关屏**：只画黑帧 + 背光降到 1/4095，不调用 `surface.rest()` / `turn_off()`。本机面板在 `[drm][bias] set bias 0` 后会卡死并被看门狗复位（见 `data/deep-blank-hang.log`）。
6. 实现配置字段：`keep_display_active`、`backlight_normal_max`、`keep_system_awake`、`backlight_power_control`、`direct_display_power`、`[led_haptics]`。
7. **LED 振动**：`/sys/class/leds/vibrator_l|r` 的 `duration/gain/activate`。
8. **输入**：先 `O_RDWR`，被策略拒绝回退只读。
9. **MTP**：默认开启（开机即 `mtp,adb`），失败恢复 adb。
10. **内存**：`/proc/meminfo` 被拒时用 `sysinfo(2)`。
11. **挂载页**：只有程序自身路径算“使用中”（与 0.3.1 一致）。
12. **EDL 兜底**：`reboot,edl` 后 5 秒仍存活则直接 `restart2("edl")`。

### payload

13. 原样注入原作者的 `/sepolicy`、`*_contexts`、`init.rc`、`ueventd.rc`、`skyward-baldur-*.rc`、SPSS 内核模块、触摸/马达固件、vintf 清单；**不重新生成**。

---

## 6. 已知取舍

| 项 | 说明 |
|---|---|
| 深度关屏 | 不做（会卡死）；息屏是“极暗黑”，面板保持供电 |
| 系统挂载 | `system` 挂在 `/mnt/system`（与 0.3.1 一致），用于读已安装系统属性 |
| qseecomd | skyward 仍会尝试启动自己的副本（被拒），已有退避；真正的在 tee 域 |
| `services not described` | 每次启动一行计数（115），不影响功能 |
| payload 来源 | 3.0.12 时代移植镜像的 sepolicy 注入 2.5.10.055 底包，**已真机验证**；官方底包再升级时建议重新测绘 |

---

## 7. 验证清单（v070 实测通过）

1. 启动进 Home（约 4 秒）；
2. 内存显示 **12.0 GB**；
3. 解密 data 成功、文件可读；
4. `sys.usb.state=mtp,adb`，电脑出现存储；
5. 息屏 15 秒 → 变暗 → 短按电源亮回，**不重启、USB 不断**；
6. 振动（左右马达）；
7. 挂载页只有 VENDOR“使用中”；
8. 改设置 → 重启 → 保留。

---

## 8. 回滚

```bash
adb shell "su -c 'dd if=/path/recovery-original.img of=/dev/block/by-name/recovery_a bs=1M conv=fsync'"
```
