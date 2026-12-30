#!/usr/bin/env python3
"""从 rules/ 单一数据源生成 hosts 与 AdGuard Home 规则，并同步 README 表格。

用法：
    python scripts/build.py          # 生成/更新所有产物
    python scripts/build.py --check  # 只校验，不修改文件；有漂移时退出码为 1
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES_DIR = ROOT / "rules"

GROUP_FILES = {
    "core": RULES_DIR / "core.txt",
    "tracking": RULES_DIR / "tracking.txt",
    "aggressive": RULES_DIR / "aggressive.txt",
}

PROFILE_GROUPS = {
    "core": ("core",),
    "balanced": ("core", "tracking"),
    "full": ("core", "tracking", "aggressive"),
}

PROFILE_LABELS = {
    "core": "保守核心档（仅广告命名域）",
    "balanced": "均衡档（核心广告 + 统计追踪）",
    "full": "激进全量档（含高风险混合服务与投屏域，慎用）",
}

LABEL_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
GLUED_IPV4_RE = re.compile(r"^(?:\d{1,3}\.){3}\d{1,3}[a-z]")
PROTECTED_NAMES = frozenset({"localhost", "localhost.localdomain"})

BEGIN_MARKER = "<!-- BEGIN GENERATED RULE TABLES -->"
END_MARKER = "<!-- END GENERATED RULE TABLES -->"


def validate_domain(domain: str, source: str = "") -> None:
    """校验域名是否适合写入 ASCII hosts / DNS 屏蔽规则。"""
    where = f"{source}: " if source else ""
    if not domain:
        raise ValueError(f"{where}域名为空")
    if not domain.isascii():
        raise ValueError(f"{where}域名包含非 ASCII 字符：{domain!r}")
    if domain != domain.lower():
        raise ValueError(f"{where}域名必须全小写：{domain!r}")
    if any(ch.isspace() for ch in domain):
        raise ValueError(f"{where}域名内部包含空白字符：{domain!r}")
    if domain in PROTECTED_NAMES:
        raise ValueError(f"{where}禁止屏蔽本机回环名称：{domain!r}")
    if len(domain) > 253:
        raise ValueError(f"{where}域名总长度超过 253 字符：{domain!r}")
    if GLUED_IPV4_RE.match(domain):
        raise ValueError(f"{where}域名开头粘连了 IPv4 地址（疑似 hosts 行缺空格）：{domain!r}")
    if domain.count(".") < 1 or domain.endswith("."):
        raise ValueError(f"{where}必须是完整的带点主机名（不接受末尾点）：{domain!r}")

    labels = domain.split(".")
    for label in labels:
        if not LABEL_RE.fullmatch(label):
            raise ValueError(f"{where}标签格式非法（只允许字母数字、连字符且首尾非连字符）：{label!r}")
    if labels[-1].isdigit():
        raise ValueError(f"{where}顶级标签不能全为数字：{domain!r}")


def parse_rule_lines(lines: list[str], source: str) -> list[tuple[str, str]]:
    """解析规则文本，支持行内注释和 `# @section 说明` 分组标记。"""
    items: list[tuple[str, str]] = []
    seen: set[str] = set()
    section = "未分组"

    for lineno, raw in enumerate(lines, start=1):
        stripped = raw.strip()
        if stripped.startswith("# @section "):
            section = stripped[len("# @section ") :].strip()
            if not section:
                raise ValueError(f"{source}:{lineno} @section 名称不能为空")
            continue
        content = raw.split("#", 1)[0].strip()
        if not content:
            continue
        tokens = content.split()
        if len(tokens) != 1:
            raise ValueError(f"{source}:{lineno} 一行只能有一个域名：{content!r}")
        domain = tokens[0]
        validate_domain(domain, f"{source}:{lineno}")
        if domain in seen:
            raise ValueError(f"{source}:{lineno} 文件内重复域名：{domain}")
        seen.add(domain)
        items.append((domain, section))
    return items


def read_rule_file(path: Path) -> list[tuple[str, str]]:
    return parse_rule_lines(path.read_text(encoding="utf-8").splitlines(), str(path.relative_to(ROOT)))


def validate_groups(
    groups: dict[str, list[tuple[str, str]]],
    allowlist: list[tuple[str, str]],
) -> None:
    """检查各屏蔽组之间无交集，且与强制白名单及保留名称无冲突。"""
    owner: dict[str, str] = {}
    for group_name, items in groups.items():
        for domain, _ in items:
            if domain in owner:
                raise ValueError(f"域名跨组重复：{domain} 同时出现在 {owner[domain]} 和 {group_name}")
            owner[domain] = group_name

    allow_domains = {d for d, _ in allowlist}
    overlap = sorted(allow_domains & set(owner))
    if overlap:
        raise ValueError(f"强制白名单与屏蔽规则冲突：{', '.join(overlap)}")
    bad_allow = sorted(PROTECTED_NAMES & allow_domains)
    if bad_allow:
        raise ValueError(f"白名单中出现无意义的本机回环项：{', '.join(bad_allow)}")


def domains_for_profile(groups: dict[str, list[tuple[str, str]]], profile: str) -> list[str]:
    return sorted(d for group in PROFILE_GROUPS[profile] for d, _ in groups[group])


def render_hosts(domains: list[str], profile: str) -> str:
    lines = [
        f"# 小米电视去广告 hosts - {PROFILE_LABELS[profile]}",
        "# 本文件由 scripts/build.py 自动生成，请勿直接手改；规则来源见 rules/ 目录。",
        "# 安全警告：请追加到原有 hosts，切勿整文件覆盖系统 hosts，务必保留原有 localhost 条目。",
        f"# 共 {len(domains)} 个域名，每个域名包含 IPv4 与 IPv6 各一行。",
        "",
    ]
    for domain in domains:
        lines.append(f"127.0.0.1 {domain}")
        lines.append(f"::1 {domain}")
    return "\n".join(lines) + "\n"


def render_adguard(domains: list[str], profile: str) -> str:
    lines = [
        f"! Title: XiaoMiTV Anti-AD ({profile})",
        "! Homepage: https://github.com/Winnie-0721/XiaoMiTV_Anti-AD",
        "! License: MIT",
        f"! Description: {PROFILE_LABELS[profile]}；||domain^ 会同时匹配所列域名的子域名。",
        f"! Rules count: {len(domains)}",
        "! 本文件由 scripts/build.py 自动生成。",
        "",
    ]
    lines.extend(f"||{domain}^" for domain in domains)
    return "\n".join(lines) + "\n"


def markdown_table(items: list[tuple[str, str]]) -> list[str]:
    lines = ["| 域名 | 说明 |", "| --- | --- |"]
    for domain, section in sorted(items, key=lambda item: item[0]):
        safe_section = section.replace("|", "\\|")
        lines.append(f"| `{domain}` | {safe_section} |")
    return lines


def render_readme_tables(
    groups: dict[str, list[tuple[str, str]]],
    allowlist: list[tuple[str, str]],
) -> str:
    core_n = len(groups["core"])
    track_n = len(groups["tracking"])
    aggr_n = len(groups["aggressive"])
    full_n = core_n + track_n + aggr_n

    lines = [
        BEGIN_MARKER,
        "",
        "| 档位 | 包含规则组 | 域名数 | hosts 文件 | AdGuard Home 文件 |",
        "| --- | --- | ---: | --- | --- |",
        f"| 保守核心档 `core` | `core` | {core_n} | [`Hosts`](Hosts) / [`dist/hosts-core.txt`](dist/hosts-core.txt) | [`dist/adguardhome-core.txt`](dist/adguardhome-core.txt) |",
        f"| 均衡档 `balanced` | `core` + `tracking` | {core_n + track_n} | [`dist/hosts-balanced.txt`](dist/hosts-balanced.txt) | [`dist/adguardhome-balanced.txt`](dist/adguardhome-balanced.txt) |",
        f"| 激进全量档 `full` | 全部屏蔽组 | {full_n} | [`dist/hosts-full.txt`](dist/hosts-full.txt) | [`dist/adguardhome-full.txt`](dist/adguardhome-full.txt) |",
        "",
        f"### 保守核心档（`core`，{core_n} 个）",
        "",
        *markdown_table(groups["core"]),
        "",
        f"### 统计与追踪档（`tracking`，{track_n} 个，仅进入均衡档与全量档）",
        "",
        *markdown_table(groups["tracking"]),
        "",
        f"### 激进可选档（`aggressive`，{aggr_n} 个，仅进入全量档）",
        "",
        "本组含大量非纯广告域，请先看表格中的分组说明再决定是否使用。",
        "",
        *markdown_table(groups["aggressive"]),
        "",
        f"### 强制白名单（`allowlist`，{len(allowlist)} 个）",
        "",
        "以下域名在任何档位中都不会被屏蔽，CI 会检查白名单与屏蔽组零交集。",
        "",
        "| 域名 | 说明 |",
        "| --- | --- |",
        *[f"| `{d}` | 米家 / 小米设备接口保护（不参与屏蔽） |" for d, _ in sorted(allowlist)],
        "",
        END_MARKER,
    ]
    return "\n".join(lines)


def replace_readme_block(text: str, generated: str) -> str:
    begin_count = text.count(BEGIN_MARKER)
    end_count = text.count(END_MARKER)
    if begin_count != 1 or end_count != 1:
        raise ValueError("README.md 中生成区块标记必须各出现且只出现一次")
    start = text.index(BEGIN_MARKER)
    end = text.index(END_MARKER) + len(END_MARKER)
    return text[:start] + generated + text[end:]


def collect_expected() -> dict[Path, str]:
    groups = {name: read_rule_file(path) for name, path in GROUP_FILES.items()}
    allowlist = read_rule_file(RULES_DIR / "allowlist.txt")
    validate_groups(groups, allowlist)

    expected: dict[Path, str] = {}
    core_content = render_hosts(domains_for_profile(groups, "core"), "core")
    # 根目录 Hosts 保留旧路径，供已有订阅兼容使用；内容与 dist/hosts-core.txt 完全一致。
    expected[ROOT / "Hosts"] = core_content

    for profile in PROFILE_GROUPS:
        domains = domains_for_profile(groups, profile)
        expected[ROOT / "dist" / f"hosts-{profile}.txt"] = render_hosts(domains, profile)
        expected[ROOT / "dist" / f"adguardhome-{profile}.txt"] = render_adguard(domains, profile)

    readme_path = ROOT / "README.md"
    readme_now = readme_path.read_text(encoding="utf-8")
    readme_new = replace_readme_block(readme_now, render_readme_tables(groups, allowlist))
    expected[readme_path] = readme_new
    return expected


def write_lf(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="只检查产物是否最新，不写文件")
    args = parser.parse_args(argv)

    try:
        expected = collect_expected()
    except (ValueError, OSError) as exc:
        print(f"[ERROR] 规则校验失败：{exc}", file=sys.stderr)
        return 2

    stale: list[str] = []
    for path, content in expected.items():
        actual = path.read_text(encoding="utf-8") if path.exists() else None
        if actual != content:
            stale.append(str(path.relative_to(ROOT)))
            if not args.check:
                write_lf(path, content)

    if args.check and stale:
        print("[ERROR] 以下生成文件与 rules/ 不同步，请运行 python scripts/build.py：")
        for item in stale:
            print(f"  - {item}")
        return 1

    if args.check:
        print(f"[OK] 规则格式、白名单隔离与 {len(expected)} 个生成产物全部通过校验。")
    else:
        print(f"[OK] 已生成/核对 {len(expected)} 个文件（其中 {len(stale)} 个有更新）。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
