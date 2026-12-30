# 小米电视去广告规则（Hosts / AdGuard Home）

本项目通过域名解析屏蔽小米电视上的部分广告与统计请求，提供 IPv4/IPv6 双栈 hosts 和 AdGuard Home 规则。

> **真实性与效果说明（请先读）**
> - 本仓库于 **2026-12-30** 完成规则清洗、误伤分级和自动化校验。本次更新做了静态格式检查与公共 DNS（DoH）抽查，**没有重新做电视真机冷启动回归测试**。
> - 旧版 README 标注的“2026.1.19 实测有效（AI总结版本）”没有提供机型、固件版本和抓包记录，不能视为对所有机型的保证。
> - 去广告效果取决于电视型号、系统版本、广告下发策略和网络环境。遇到广告复发或功能异常，请按文末模板反馈，并附上 DNS 查询日志。

## 一、使用前必须了解的安全事项

1. **在电视本机改 hosts 时，只能追加，不能整文件覆盖。** 系统原有的 `127.0.0.1 localhost` 和 `::1 localhost` 必须保留，否则本机回环域名解析会受影响。
2. **电视本机改 `/system/etc/hosts` 通常需要 root 权限并重新挂载分区。** 部分机型存在 system 分区写保护、AVB 校验或 OTA 覆盖限制。普通用户优先用 AdGuard Home 或路由器 DNS 过滤。
3. **域名级屏蔽无法只删广告字段。** 如果一个域名同时下发配置、内容和广告，把它指向本机会连带影响正常功能，所以本仓库把这类域名放进了 `aggressive` 激进组，而不是默认组。
4. **hosts 和 DNS 屏蔽有天然边界。** 它拦不住 IP 直连、应用内置加密 DNS（DoH）、已缓存的广告，也拦不住与正常内容合并在同一接口里的贴片广告。应用或系统缓存 DNS 时，修改后可能需要清理缓存或重启电视。

## 二、规则档位与下载地址

各档位的域名表格由 `scripts/build.py` 自动生成，并与 `rules/` 目录保持一致。`api.io.mi.com` 和 `device.io.mi.com` 在所有档位中都不会被屏蔽（CI 强制检查）。

<!-- BEGIN GENERATED RULE TABLES -->

| 档位 | 包含规则组 | 域名数 | hosts 文件 | AdGuard Home 文件 |
| --- | --- | ---: | --- | --- |
| 保守核心档 `core` | `core` | 6 | [`Hosts`](Hosts) / [`dist/hosts-core.txt`](dist/hosts-core.txt) | [`dist/adguardhome-core.txt`](dist/adguardhome-core.txt) |
| 均衡档 `balanced` | `core` + `tracking` | 11 | [`dist/hosts-balanced.txt`](dist/hosts-balanced.txt) | [`dist/adguardhome-balanced.txt`](dist/adguardhome-balanced.txt) |
| 激进全量档 `full` | 全部屏蔽组 | 54 | [`dist/hosts-full.txt`](dist/hosts-full.txt) | [`dist/adguardhome-full.txt`](dist/adguardhome-full.txt) |

### 保守核心档（`core`，6 个）

| 域名 | 说明 |
| --- | --- |
| `ad.mi.com` | 小米广告域 |
| `ad.xiaomi.com` | 小米广告域 |
| `ad1.xiaomi.com` | 小米广告域 |
| `api.ad.xiaomi.com` | 小米广告域 |
| `sdkconfig.ad.xiaomi.com` | 小米广告域 |
| `t7z.cupid.ptqy.gitv.tv` | 第三方视频广告子域 |

### 统计与追踪档（`tracking`，5 个，仅进入均衡档与全量档）

| 域名 | 说明 |
| --- | --- |
| `data.mistat.xiaomi.com` | 小米统计与追踪域 |
| `metok.sys.miui.com` | 小米统计与追踪域 |
| `mitv.tracking.miui.com` | 小米统计与追踪域 |
| `stat.pandora.xiaomi.com` | 小米统计与追踪域 |
| `tat.pandora.xiaomi.com` | 小米统计与追踪域 |

### 激进可选档（`aggressive`，43 个，仅进入全量档）

本组含大量非纯广告域，请先看表格中的分组说明再决定是否使用。

| 域名 | 说明 |
| --- | --- |
| `ad.hpplay.cn` | 乐播广告命名候选子域 |
| `adcdn.hpplay.cn` | 乐播广告命名候选子域 |
| `adeng.hpplay.cn` | 乐播广告命名候选子域 |
| `api.dianshihome.com` | 第三方直播与视频历史域 |
| `api.hpplay.com.cn` | 乐播接口 / 配置 / CDN / 升级域（高风险） |
| `broker.mqtt.pandora.xiaomi.com` | 推送与设备消息通道 |
| `bss.pandora.xiaomi.com` | 系统 / 商店 / 酷云混合业务域 |
| `cdn.hpplay.com.cn` | 乐播接口 / 配置 / CDN / 升级域（高风险） |
| `cloud.hpplay.cn` | 乐播接口 / 配置 / CDN / 升级域（高风险） |
| `conf.hpplay.cn` | 乐播接口 / 配置 / CDN / 升级域（高风险） |
| `config.kuyun.com` | 系统 / 商店 / 酷云混合业务域 |
| `de.pandora.xiaomi.com` | 系统 / 商店 / 酷云混合业务域 |
| `dvb.pandora.xiaomi.com` | 系统 / 商店 / 酷云混合业务域 |
| `file.xmpush.xiaomi.com` | 推送与设备消息通道 |
| `fix.hpplay.cn` | 乐播接口 / 配置 / CDN / 升级域（高风险） |
| `ftp.hpplay.com.cn` | 乐播接口 / 配置 / CDN / 升级域（高风险） |
| `g.dtv.cn.miaozhan.com` | 第三方直播与视频历史域 |
| `gallery.pandora.xiaomi.com` | 系统 / 商店 / 酷云混合业务域 |
| `h5.hpplay.com.cn` | 乐播接口 / 配置 / CDN / 升级域（高风险） |
| `hotupgrade.hpplay.cn` | 乐播接口 / 配置 / CDN / 升级域（高风险） |
| `hpplay.cdn.cibn.cc` | 乐播接口 / 配置 / CDN / 升级域（高风险） |
| `image.hpplay.cn` | 乐播接口 / 配置 / CDN / 升级域（高风险） |
| `jellyfish.pandora.xiaomi.com` | 系统 / 商店 / 酷云混合业务域 |
| `leboapi.hpplay.com.cn` | 乐播接口 / 配置 / CDN / 升级域（高风险） |
| `logonext.tv.kuyun.com` | 系统 / 商店 / 酷云混合业务域 |
| `milink.pandora.xiaomi.com` | 系统 / 商店 / 酷云混合业务域 |
| `misc.pandora.xiaomi.com` | 系统 / 商店 / 酷云混合业务域 |
| `mishop.pandora.xiaomi.com` | 系统 / 商店 / 酷云混合业务域 |
| `o2o.api.xiaomi.com` | 系统 / 商店 / 酷云混合业务域 |
| `pandora.mi.com` | 系统 / 商店 / 酷云混合业务域 |
| `pin.hpplay.cn` | 乐播接口 / 配置 / CDN / 升级域（高风险） |
| `prime.dianshihome.com` | 第三方直播与视频历史域 |
| `redirect.pandora.xiaomi.com` | 系统 / 商店 / 酷云混合业务域 |
| `register.xmpush.xiaomi.com` | 推送与设备消息通道 |
| `rp.hpplay.cn` | 乐播接口 / 配置 / CDN / 升级域（高风险） |
| `rp.hpplay.com.cn` | 乐播接口 / 配置 / CDN / 升级域（高风险） |
| `sl.hpplay.cn` | 乐播接口 / 配置 / CDN / 升级域（高风险） |
| `tv.weixin.pandora.xiaomi.com` | 系统 / 商店 / 酷云混合业务域 |
| `tvapp.hpplay.cn` | 乐播接口 / 配置 / CDN / 升级域（高风险） |
| `tvmanager.pandora.xiaomi.com` | 系统 / 商店 / 酷云混合业务域 |
| `tvmgr.pandora.xiaomi.com` | 系统 / 商店 / 酷云混合业务域 |
| `upgrade.mishop.pandora.xiaomi.com` | 系统 / 商店 / 酷云混合业务域 |
| `userapi.hpplay.com.cn` | 乐播接口 / 配置 / CDN / 升级域（高风险） |

### 强制白名单（`allowlist`，2 个）

以下域名在任何档位中都不会被屏蔽，CI 会检查白名单与屏蔽组零交集。

| 域名 | 说明 |
| --- | --- |
| `api.io.mi.com` | 米家 / 小米设备接口保护（不参与屏蔽） |
| `device.io.mi.com` | 米家 / 小米设备接口保护（不参与屏蔽） |

<!-- END GENERATED RULE TABLES -->

### 文件格式怎么选

- **AdGuard Home 文件**：使用 `||domain^` 规则。一条规则同时作用于 IPv4（A）和 IPv6（AAAA），**还会匹配所列域名的下一级子域名**，作用范围比 hosts 大。
- **hosts 文件**：每行一个精确主机名映射到 `127.0.0.1` 和 `::1`，不自动匹配未列出的子域名。根目录的 [`Hosts`](Hosts) 保留旧的大写路径是为了兼容已有订阅链接，内容已从旧版的宽泛列表收窄为保守核心档 `core`。

## 三、订阅与安装方法

### 方式 A：AdGuard Home（推荐，风险最可控）

1. 在 AdGuard Home 后台进入 **过滤器 → DNS 封锁清单**。
2. 点击 **添加封锁清单 → 添加自定义列表**，填入对应档位的 raw 地址，例如：
   - 保守核心档：`https://raw.githubusercontent.com/Winnie-0721/XiaoMiTV_Anti-AD/main/dist/adguardhome-core.txt`
   - 均衡档：`https://raw.githubusercontent.com/Winnie-0721/XiaoMiTV_Anti-AD/main/dist/adguardhome-balanced.txt`
3. 保存并刷新过滤器。AdGuard Home 的拦截列表本身也支持标准 hosts 文本格式，所以也可以直接订阅 `Hosts`。
4. 确认电视的 DNS 指向运行 AdGuard Home 的设备。如果电视硬编码了 DNS 或开启了应用内加密 DNS，你需要先在路由器侧确认查询确实到达 AdGuard Home。
5. 在 AdGuard Home 的查询日志里观察被拦截的域名，检查是否出现正常服务域名，并验证乐播投屏、应用商店、系统升级和米家功能。

### 方式 B：路由器 / OpenWrt 自定义 hosts

1. 把 [`Hosts`](Hosts)（或 `dist/hosts-*.txt`）的内容加入路由器的自定义 hosts 功能。
2. 注意：在部分 OpenWrt/dnsmasq 配置中，单纯修改 `/etc/hosts` 不一定会被 DNS 服务采用。你需要确认 dnsmasq 加载了该 hosts 文件，并且电视的网关/DNS 指向这台路由器。
3. 修改后在路由器上检查解析结果，并重启电视或清理网络连接缓存。
4. 如果你的网络环境习惯使用 `0.0.0.0` 作为黑洞地址，可以在路由器自定义规则里替换回环地址；保持 IPv4/IPv6 一致即可。

### 方式 C：电视本机 `/etc/hosts`（仅限已 root 的高级用户）

1. 先备份原 hosts 文件（例如复制到 `/sdcard/hosts.bak`）。
2. 检查原文件里是否包含 `localhost` 映射，**不要用下载的 `Hosts` 文件直接替换它**。
3. 在保留原内容的前提下，把所需档位的映射行追加到末尾。下载用文本文件应使用 LF 换行和 UTF-8 编码。
4. 保存并按机型要求重新挂载分区或重启电视。部分电视写入 `/system` 后可能无法通过 OTA 升级校验，升级系统前建议先恢复原 hosts。
5. 回滚方法：把备份文件复制回原路径并恢复原有权限，然后重启或刷新解析缓存。

## 四、如何验证是否生效

- 在路由器或 AdGuard Home 查询日志里确认：触发广告时请求的域名是否出现、是否被规则命中。
- 在允许的情况下用 `ping` / `nslookup` 检查目标域名是否解析到回环或黑洞地址。注意 `ping` 不通不等于规则没生效，要看解析结果。
- 记录冷启动开机广告、屏保画报、桌面信息流和视频前贴片的实际表现，不要只看一次待机唤醒。
- 每次修改后固定回归检查：小米应用商店下载、系统更新、乐播投屏、米家 App、应用推送和语音搜索。

## 五、本次清洗（2026-12-30）改了什么

- 修复了旧 `Hosts` 第 37–38 行 `127.0.0.1gvod...` / `::1gvod...` 缺空格的问题；因该域名当前 DoH 查询为 NXDOMAIN，先放入 [`candidates/README.md`](candidates/README.md) 观察，未放进生成档位。
- 修正了旧第 103–104 行把 `b.netcheck.gallery.pandora.xiaomi.com` 的点号写成空格的问题；该完整域名当前同样返回 NXDOMAIN，暂存候选区。
- 移除了 10 个混入中文“市场”的非法/无效 hosts 主机名（原第 55–74 行）。没有盲目把它们改回 `f1.market...` 加入默认组，因为该域名涉及应用商店 APK 下载的可能用途。详细说明见候选区文档。
- 去除了 `api.ad.xiaomi.com` 重复的一组 IPv4/IPv6 规则。
- 将默认的 `Hosts` 收窄为 6 个广告命名明确的域名，去掉了旧版中混在一起的：
  - Bugly 崩溃上报（`android.bugly.qq.com`）；
  - 小米推送注册/相关域名（`xmpush`）；
  - 大量乐播投屏接口、配置、升级、CDN 域（`hpplay` 属于乐播投屏，不是惠普）；
  - Pandora 主域、重定向、设备连接、商店、MQTT 等混合业务域。
- 旧版 `Hosts` 有 8 个生效侧域名漏写进了 README 表格（另有 `b.netcheck` 拆分异常等问题）。现在统一以 `rules/` 为单一数据源，由脚本自动生成 README 表格和 `Hosts`/`dist/` 文件，不再手工维护两份名单。
- 原 README 表里有、实际在 `Hosts` 末尾被注释掉的 `api.io.mi.com` 和 `device.io.mi.com` 现在统一归入强制白名单，并在所有生成文件中排除。
- 将候选但未核实的域名集中放在 [`candidates/README.md`](candidates/README.md)，避免被误订阅。

## 六、维护者：修改规则与本地检查

请只修改 `rules/` 和 `candidates/README.md`，不要手改生成产物。提交前运行：

```bash
python scripts/build.py
python -m unittest discover -s tests -v
python scripts/build.py --check
```

校验规则包括：

- 域名必须是全小写、纯 ASCII 的合法主机名（禁止中文字符、内部空格、单标签和 `localhost`）。
- 每个屏蔽文件内部不能重复，不同屏蔽组之间也不能重复。
- `rules/allowlist.txt` 与所有屏蔽组交集必须为空。
- `Hosts`、`dist/` 下文件和本 README 的表格区块必须与 `rules/` 同步，CI 会自动检查。

提交新增域名时，请提供：机型与固件版本、触发场景、DNS 查询日志或抓包证据、是否复测过商店下载与投屏功能。

## 七、许可

MIT License，见 [LICENSE](LICENSE)。
