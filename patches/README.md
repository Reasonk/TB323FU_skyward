# 补丁索引

`apply_patches.py` 按文件名顺序应用本目录的脚本。每个脚本是“断言 + 字符串替换”：
上游改了对应代码时它会**报错退出**，不会静默跳过——这时按语义手工落实。

编号即应用顺序（01 最早）。**最终状态以 `source/` 为准**；本目录用于把改动搬到未来的上游版本。

| 文件 | 作用 |
|---|---|
| 01-patch_secure.py | SPU weaver：`WEAVERS` 增加 `weaver-service-spu-qti`（`Through::Nothing`） |
| 02-patch_info.py | `skyward-info` 的 RAM/存储/电池读取可降级 |
| 03-patch_hold.py | 失败时不退出，重新拉起 adb 并常驻（抓日志用） |
| 04-patch_permissive.py | 早期尝试（init 写 enforce），**已证明无效**，仅留档 |
| 05-patch_backlight.py | 背光读不到 DT 参数时退回整段量程 |
| 06-patch_battery.py | 电池读取失败不退出 |
| 07-patch_adb_on_error.py | 出错时恢复 adb |
| 08-patch_sleep.py | 写 `/sys/power/mem_sleep` 失败只记日志 |
| 09-patch_input_mtp.py | 输入只读打开；MTP 失败后恢复 adb |
| 10-fix_input.py | 自行枚举 `/dev/input`（只读），避开 evdev 的 O_RDWR |
| 11-patch_screenoff.py | 默认息屏改“永不”（后由 35 恢复为 120 秒） |
| 12-patch_charging.py | 充电界面不关屏（后由 35 恢复上游逻辑） |
| 13-patch_ueventd.py | `/dev/pts` 等不可读目录跳过 |
| 14-patch_ueventd2.py | 单节点 chown 失败跳过 |
| 15-patch_fw.py | 固件回退写 `/proc/.../force_sysfs_fallback` 失败不致命 |
| 16-patch_bringup.py | 固件/分区挂载/模块加载失败只记日志 |
| 17-patch_publish.py | 清单目录 chmod 失败不致命 |
| 18-patch_publish2.py | 无需补写的服务时不写 `phone.xml` |
| 19-patch_park.py | `/skyward/park`、`/skyward/persist` 改到 `/skyward/run`（tmpfs 可写） |
| 20-patch_started.py | `/vendor/x` 有 `/system/x` 副本时改用副本 |
| 21-patch_untold.py | “未描述服务”只记数量，不刷屏 |
| 22-patch_cfg_spu.py | 配置里去掉 SPU 服务（改由 init rc 启动） |
| 23-patch_naming.py | 执行手机脚本命名机型失败只记日志 |
| 24-patch_declared.py | `declared()` 查询失败按“已描述”处理 |
| 25-patch_services.py | 配置服务启动失败不致命 |
| 26-patch_v031.py | 一次设四个 SPSS 属性（后由 37 改为分阶段） |
| 27-patch_v032.py | `running()` 用 cmdline/comm 兜底；`end_left` 不杀别的域；日志限流 |
| 28-patch_v033.py | EDL 兜底：5 秒后直接 `restart2("edl")` |
| 29-patch_v041.py | 内存用 `sysinfo(2)` 回退（0.3.1 的做法） |
| 30-patch_v043.py | 设置 `sys.usb.config_disable=0`（**被策略拒，无效**，41 已撤销） |
| 31-patch_v044.py | supervise 失败退避 |
| 32-patch_v044b.py | 31 的编译修正 |
| 33-patch_v045.py | 开屏前等待 `/dev/dri/card0`（最长 20 秒） |
| 34-patch_v050.py | 挂载页不再扫 `/proc` 持有者；默认文件传输开启；未描述服务计数 |
| 35-patch_clean1.py | 配置字段（`backlight_normal_max`/`keep_display_active`/`direct_display_power`/`backlight_power_control`/`keep_system_awake`/`[led_haptics]`）；恢复息屏 120s 与充电界面上游逻辑；输入 O_RDWR 失败回退只读 |
| 36-patch_clean2.py | LED 马达（`Motor` 枚举）与 UI 接线；`keep_display_active` 强制不间断；`keep_system_awake` 禁止休眠 |
| 37-patch_clean3.py | 分阶段 SPSS 探测（等 `init.svc.vendor.keymint` / `spdaemon` / `spu_weaver`） |
| 38-patch_v062.py | 起不来的程序不再等 20 秒（`UNSTARTABLE` 集合） |
| 39-patch_v063.py | 挂载页“使用中”只按程序自身路径判定 |
| 40-patch_v064.py | 息屏只降背光到 1/4095，不调 `rest()/turn_off()`（规避 bias 关断卡死） |
| 41-clean_usb.py | 撤销 30 的 `sys.usb.config_disable` |

> 历史脚本（04、11、12、26、30）是为了保留完整演进记录；其中 11/12 的效果由 35 覆盖，
> 26 由 37 覆盖，30 由 41 撤销。按顺序执行可以得到 `source/` 的状态。
