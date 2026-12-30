# 候选与隔离区（不参与生成）

本目录只用于记录已下架或待抓包确认的条目，**不要直接把这里的域名整段导入屏蔽列表**。
核查日期：2026-12-30。DNS 状态来自阿里公共 DNS（DoH）查询；部分 NXDOMAIN 结果用 Google DoH 做了交叉确认。

## 一、已移出所有生成档位的域名

| 域名 | 原仓库位置/问题 | 处理原因 |
|---|---|---|
| `android.bugly.qq.com` | 原规则生效，说明为“腾讯Bugly广告统计” | Bugly 主要用于崩溃、ANR 和异常上报，并非广告下发域。若用户只是想去广告，不应默认屏蔽它。 |
| `gsyxvip.com` | 原规则生效，说明为“高速下载会员广告” | 公开检索中该域名还对应企业网站，与说明对不上；虽然当前能解析到 CDN IP，但用途缺乏证据。 |
| `staging.ai.api.xiaomi.com` | 原规则生效 | 命名属于 staging 测试环境，且阿里公共 DNS 与 Google DoH 均返回 NXDOMAIN。 |
| `gvod.aiseejapp.atianqi.com` | 原第 37–38 行写成 `127.0.0.1gvod...` 和 `::1gvod...`，IP 后缺空格 | 已修正原拼接错误并记录于此，但本次公共 DNS 查询返回 NXDOMAIN，先不进入默认或全量档。 |
| `b.netcheck.gallery.pandora.xiaomi.com` | 原第 103–104 行写成 `b.netcheck gallery.pandora.xiaomi.com`（点号变空格） | 原写法会被 hosts 当成两个独立主机名解析；修正后的完整域名本次公共 DNS 查询同样返回 NXDOMAIN。 |

## 二、10 个含中文“市场”的损坏条目

原 `Hosts` 第 55–74 行包含以下 10 个非 ASCII 条目（每个域名原来各写了一次 IPv4 和一次 IPv6）：

- `f1市场.xiaomi.com` ～ `f5市场.xiaomi.com`
- `f1市场.mi-img.com` ～ `f5市场.mi-img.com`

公开早期小米电视规则中常见写法是 `f1.market.xiaomi.com` 等（`.market` 疑似被翻译成了“市场”）。本仓库**没有直接把它们恢复后放进默认组**，原因有两个：

1. 原错误从首次提交就存在，git 历史中没有未经改写的原始版本可供核对。
2. `f1.market.xiaomi.com` 当前仍能正常解析，且公开示例中出现过用它下载应用商店 APK（`/download/AppStore/...apk`）的用法。直接封禁可能影响应用商店下载。

如果后续真机抓包证明某个具体主机名只承担广告流量，再由维护者单独提交证据加入 `rules/`。

## 三、可作为抓包起点的候选（未启用）

- `adv.sec.miui.com`：出现在其他公开小米广告规则中，2026-12-30 在公共 DNS 下可正常解析；是否仍承担你机型的广告流量，需要以 DNS 查询日志或抓包为准。
- 不建议直接合并第三方全量列表：部分列表包含 `appstore.pandora.xiaomi.com`、`ota.cdn.pandora.xiaomi.com` 等应用商店或系统升级域名，直接合并容易误伤正常升级。
