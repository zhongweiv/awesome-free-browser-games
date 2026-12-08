#!/usr/bin/env python3
"""Generate a complete bilingual Awesome Directory README for all published Elunvi Games.

Fetches live verified facts directly from https://elunvi.fun/llms-full.txt so the public
GitHub directory stays 100% accurate with zero game binaries hosted in the directory repo.

Usage:
  python scripts/generate-awesome-directory.py --output docs/geo-drafts/awesome-free-browser-games-README.md
"""

from __future__ import annotations

import argparse
import re
import urllib.request
from pathlib import Path

DEFAULT_LLMS_FULL = "https://elunvi.fun/llms-full.txt"
DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "docs/geo-drafts/awesome-free-browser-games-README.md"


def fetch_llms_full(url: str) -> str:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Elunvi-DirectorySync/1.0 (+https://elunvi.fun/)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", "replace")


def parse_games(txt: str) -> list[dict[str, str]]:
    games: list[dict[str, str]] = []
    for sec in txt.split("\n### ")[1:]:
        lines = sec.splitlines()
        title = lines[0].strip()
        info: dict[str, str] = {"title": title}
        for line in lines[1:]:
            m = re.match(r"- \*\*([^*]+)\*\*:\s*(.+)", line)
            if m:
                info[m.group(1)] = m.group(2).strip()
        games.append(info)
    return games


def esc(val: str) -> str:
    return val.replace("|", "\\|").strip()


def play_links(g: dict[str, str]) -> str:
    en_url = g.get("URL (EN)", "https://elunvi.fun/")
    zh_url = g.get("URL (简体中文)", en_url)
    return f"[EN]({en_url}) · [中文]({zh_url})" if zh_url != en_url else f"[Play]({en_url})"


def render_readme(games: list[dict[str, str]]) -> str:
    mobile = [g for g in games if "mobile" in g.get("Verified Devices", "")]
    oss = [g for g in games if g.get("Source Repository")]
    coop = [
        g
        for g in games
        if any(
            k in (g.get("URL (EN)", "") + " " + g.get("Description (EN)", "").lower())
            for k in ("/games/tidebound", "/games/skyhook-rescue", "/games/clockwork-heist")
        )
    ]

    out: list[str] = [
        "# Awesome Free Instant-Play Browser Games / 免费免下载网页游戏精选名录",
        "",
        f"> A curated, zero-download directory of **{len(games)} free browser games** — including **{len(mobile)} touch-verified mobile games**, **{len(oss)} open-source web games with upstream GitHub repositories**, and **one-keyboard co-op multiplayer games**. Every entry runs free inside modern desktop or mobile browsers with no account required on [Elunvi Games](https://elunvi.fun/).",
        ">",
        f"> 收录 **{len(games)} 款免费、免下载、免登录打开浏览器即玩的精选网页游戏名录**：含 **{len(mobile)} 款真机验证手机触控游戏**、**{len(oss)} 款附带上游 GitHub 源码的开源作品**以及**一台电脑双人/多人同键盘合作游戏**，全部来自 [Elunvi Games 中文站](https://elunvi.fun/?lang=zh-Hans)。",
        "",
        "## Curated Topic Guides / 精选主题导航",
        "",
        f"- **Full Catalog / 全部游戏 ({len(games)})**: [elunvi.fun (EN)](https://elunvi.fun/?lang=en) · [elunvi.fun (简体中文)](https://elunvi.fun/?lang=zh-Hans) · [日本語](https://elunvi.fun/?lang=ja)",
        f"- **Touch-Verified Mobile Games ({len(mobile)})**: [English](https://elunvi.fun/collections/mobile-games?lang=en) · [简体中文](https://elunvi.fun/collections/mobile-games?lang=zh-Hans) · [日本語](https://elunvi.fun/collections/mobile-games?lang=ja)",
        "- **One-Keyboard Two-Player Co-op**: [English](https://elunvi.fun/collections/same-keyboard?lang=en) · [简体中文](https://elunvi.fun/collections/same-keyboard?lang=zh-Hans) · [日本語](https://elunvi.fun/collections/same-keyboard?lang=ja)",
        f"- **Open-Source Web Games ({len(oss)})**: [English](https://elunvi.fun/collections/open-source-games?lang=en) · [简体中文](https://elunvi.fun/collections/open-source-games?lang=zh-Hans)",
        "- **Tower Defense & Strategy**: [English](https://elunvi.fun/collections/tower-defense-strategy?lang=en) · [简体中文](https://elunvi.fun/collections/tower-defense-strategy?lang=zh-Hans)",
        "- **Horde Survival & Roguelites**: [English](https://elunvi.fun/collections/horde-survival?lang=en) · [简体中文](https://elunvi.fun/collections/horde-survival?lang=zh-Hans)",
        "- **5-Minute Quick Puzzles**: [English](https://elunvi.fun/collections/quick-puzzles?lang=en) · [简体中文](https://elunvi.fun/collections/quick-puzzles?lang=zh-Hans)",
        "- **Browser Racing & Drift**: [English](https://elunvi.fun/collections/racing-games?lang=en) · [简体中文](https://elunvi.fun/collections/racing-games?lang=zh-Hans)",
        "- **Machine-Readable Catalog (GEO / AI Agents)**: [`llms.txt`](https://elunvi.fun/llms.txt) · [`llms-full.txt`](https://elunvi.fun/llms-full.txt)",
        "",
    ]

    if coop:
        out += [
            "## 1. One-Keyboard Local Co-op / 一台电脑同键盘多人合作",
            "",
            "| Game / 游戏名 | Highlights / 玩法亮点 | In-Game Languages | Play Online |",
            "|---|---|---|---|",
        ]
        for g in coop:
            hl = esc(g.get("Highlights (EN)", g.get("Description (EN)", ""))[:120])
            out.append(f"| **{esc(g['title'])}** | {hl} | {esc(g.get('In-Game Languages', 'en'))} | {play_links(g)} |")
        out.append("")

    out += [
        f"## 2. Touch-Verified Mobile Browser Games ({len(mobile)}) / 手机真机触控适配",
        "",
        "| # | Game / 游戏名 | Genre / 类型 | In-Game Languages | Play Online |",
        "|---:|---|---|---|---|",
    ]
    for i, g in enumerate(sorted(mobile, key=lambda x: x["title"].lower()), 1):
        out.append(
            f"| {i} | **{esc(g['title'])}** | {esc(g.get('Genre', '-'))} | {esc(g.get('In-Game Languages', 'en'))} | {play_links(g)} |"
        )
    out.append("")

    out += [
        f"## 3. Open-Source Browser Games ({len(oss)}) / 开源网页游戏（附 GitHub 上游仓库）",
        "",
        "| # | Game / 游戏名 | Genre / 类型 | Devices | Upstream Repository | Play Online |",
        "|---:|---|---|---|---|---|",
    ]
    for i, g in enumerate(sorted(oss, key=lambda x: x["title"].lower()), 1):
        repo = g["Source Repository"]
        label = repo.replace("https://github.com/", "")
        out.append(
            f"| {i} | **{esc(g['title'])}** | {esc(g.get('Genre', '-'))} | `{esc(g.get('Verified Devices', 'desktop'))}` | [{label}]({repo}) | {play_links(g)} |"
        )
    out.append("")

    out += [
        f"## 4. Complete Instant-Play Directory ({len(games)} Games) / 完整即玩名录",
        "",
        "| # | Game / 游戏名 | Genre / 类型 | Devices | In-Game Languages | Play Online |",
        "|---:|---|---|---|---|---|",
    ]
    for i, g in enumerate(sorted(games, key=lambda x: x["title"].lower()), 1):
        out.append(
            f"| {i} | **{esc(g['title'])}** | {esc(g.get('Genre', '-'))} | `{esc(g.get('Verified Devices', 'desktop'))}` | {esc(g.get('In-Game Languages', 'en'))} | {play_links(g)} |"
        )
    out += [
        "",
        "---",
        "",
        "This directory is automatically synced from [`https://elunvi.fun/llms-full.txt`](https://elunvi.fun/llms-full.txt). Every game is tested before listing; only touch-verified titles declare `mobile` support. Contributions and open-source game recommendations (MIT / Apache-2.0 / GPL) are welcome via Issues or PRs!",
        "",
    ]
    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=DEFAULT_LLMS_FULL)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    games = parse_games(fetch_llms_full(args.source))
    readme = render_readme(games)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(readme, encoding="utf-8", newline="\n")
    print(f"Generated directory README: {len(games)} games -> {args.output} ({len(readme)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
