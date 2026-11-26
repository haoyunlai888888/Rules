#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""自用代理分流规则集生成器。
域名数据有两个来源：
1. merged_rules.py：从 v2fly domain-list-community（持续维护）+
   blackmatrix7 合并来的大列表（OpenAI / Claude / Gemini / Perplexity /
   MetaAI / Telegram / Google / Streaming），用 sources/merge.py 重新生成。
2. 下面 RULES 里的手写列表：v2fly 没有覆盖的 AI 服务。
改手写列表后直接运行本脚本；想更新大列表先跑 sources/merge.py。
规则集按服务单独分，不做大合集。
目录结构照 blackmatrix7 的做法：
  rule/<软件>/<规则集>/<规则集>.list（或 .yaml）+ README.md
"""
import os
from datetime import datetime

from merged_rules import MERGED

BASE = os.path.dirname(os.path.abspath(__file__))
REPO = "https://github.com/haoyunlai888888/Rules"
RAW = "https://raw.githubusercontent.com/haoyunlai888888/Rules/main"
UPDATED = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# 手写列表：v2fly 没有的 AI 服务。字符串=后缀，("DOMAIN", x)=精确域名，("IP", x)=IP 段
RULES = {
    "Copilot": [
        "copilot.microsoft.com", "copilot.cloud.microsoft",
        "sydney.bing.com",
    ],
    "Grok": [
        "grok.com", "x.ai",
    ],
    "DeepSeek": [
        "deepseek.com",
    ],
    "Kimi": [
        "kimi.com", "moonshot.cn",
    ],
    "Doubao": [
        "doubao.com",
    ],
    "Zhipu": [
        "zhipuai.cn", "bigmodel.cn", "chatglm.cn",
    ],
    "Midjourney": [
        "midjourney.com",
    ],
    "Cursor": [
        "cursor.com", "cursor.sh",
    ],
    "Poe": [
        "poe.com",
    ],
    "CharacterAI": [
        "character.ai",
    ],
    "HuggingFace": [
        "huggingface.co", "hf.co",
    ],
    "Mistral": [
        "mistral.ai",
    ],
    "Groq": [
        "groq.com",
    ],
    "Together": [
        "together.ai",
    ],
    "Cohere": [
        "cohere.com", "cohere.ai",
    ],
    "Stability": [
        "stability.ai",
    ],
    "Runway": [
        "runwayml.com",
    ],
    "ElevenLabs": [
        "elevenlabs.io",
    ],
    "Leonardo": [
        "leonardo.ai",
    ],
    "Suno": [
        "suno.com",
    ],
    "V0": [
        "v0.dev",
    ],
    "Replicate": [
        "replicate.com",
    ],
}

DESCRIPTIONS = {
    "OpenAI": "ChatGPT",
    "Claude": "Claude",
    "Gemini": "Gemini",
    "Perplexity": "Perplexity",
    "Copilot": "微软 Copilot",
    "Grok": "Grok (xAI)",
    "DeepSeek": "DeepSeek",
    "Kimi": "Kimi (月之暗面)",
    "Doubao": "豆包",
    "Zhipu": "智谱 (ChatGLM)",
    "Midjourney": "Midjourney",
    "Cursor": "Cursor",
    "Poe": "Poe",
    "CharacterAI": "Character.AI",
    "HuggingFace": "Hugging Face",
    "Mistral": "Mistral",
    "Groq": "Groq",
    "Together": "Together AI",
    "Cohere": "Cohere",
    "Stability": "Stability AI",
    "Runway": "Runway",
    "ElevenLabs": "ElevenLabs",
    "Leonardo": "Leonardo AI",
    "Suno": "Suno",
    "V0": "v0 (Vercel)",
    "MetaAI": "Meta AI / Llama",
    "Replicate": "Replicate",
    "Telegram": "Telegram 域名 + 官方 IP 段",
    "Google": "Google 全家桶 + 各国域名",
    "Streaming": "Netflix / YouTube / Disney+ / Hulu / Max / Prime Video / Spotify / Twitch 等",
    "AdBlock": "常见广告联盟和统计域名 (精选版)",
}

# 每个软件单独一个目录；Surge / 小火箭 / Loon 格式相同但分开放
# (app名, 扩展名, 格式, 展示名)
APPS = [
    ("Surge", "list", "surge", "Surge"),
    ("Shadowrocket", "list", "surge", "Shadowrocket"),
    ("Loon", "list", "surge", "Loon"),
    ("QuantumultX", "list", "qx", "Quantumult X"),
    ("Clash", "yaml", "clash", "Clash"),
]

# AdBlock 沿用之前的手写精选列表
ADBLOCK = [
    "doubleclick.net", "googlesyndication.com",
    "googleadservices.com", "google-analytics.com",
    "googletagmanager.com", "googletagservices.com",
    "adservice.google.com", "pagead2.googlesyndication.com",
    "amazon-adsystem.com", "ads.amazon.com",
    "scorecardresearch.com", "quantserve.com", "outbrain.com",
    "taboola.com", "criteo.com", "adnxs.com",
    "rubiconproject.com", "pubmatic.com", "openx.net",
    "moatads.com", "doubleverify.com", "adsafeprotected.com",
    "hotjar.com", "mixpanel.com", "amplitude.com", "segment.com",
    "branch.io", "appsflyer.com", "adjust.com", "applovin.com",
    "unityads.unity3d.com", "ads.yahoo.com", "advertising.com",
    "adsrvr.org", "smartadserver.com", "adform.net", "mathtag.com",
    "pos.baidu.com", "cpro.baidu.com", "dup.baidustatic.com",
    "mopub.com", "ads.mopub.com", "inmobi.com", "chartbeat.com",
    "fullstory.com", "logrocket.com", "mouseflow.com",
    "crazyegg.com", "optimizely.com", "newrelic.com",
    "cloudflareinsights.com",
]


def normalize(entries):
    """统一成 (kind, value) 列表并去重排序：kind 是 SUFFIX / DOMAIN / IP"""
    out = []
    seen = set()
    for e in entries:
        if isinstance(e, tuple):
            kind, val = e
        elif "/" in e and e.split("/")[0][0].isdigit():
            kind, val = "IP", e
        else:
            kind, val = "SUFFIX", e
        if (kind, val) in seen:
            continue
        seen.add((kind, val))
        out.append((kind, val))
    # 精确域名被后缀覆盖的去掉；窄后缀被宽后缀覆盖的去掉
    suffixes = {v for k, v in out if k == "SUFFIX"}
    pruned = []
    for kind, val in out:
        if kind == "DOMAIN" and any(
            val == s or val.endswith("." + s) for s in suffixes
        ):
            continue
        if kind == "SUFFIX" and any(
            val != s and val.endswith("." + s) for s in suffixes
        ):
            continue
        pruned.append((kind, val))
    order = {"DOMAIN": 0, "SUFFIX": 1, "IP": 2}
    pruned.sort(key=lambda kv: (order[kv[0]], kv[1]))
    return pruned


def counts(entries):
    c = {"DOMAIN": 0, "SUFFIX": 0, "IP": 0}
    for kind, _ in entries:
        c[kind] += 1
    c["TOTAL"] = len(entries)
    return c


def header_lines(name, entries, style):
    """文件头统计，和 blackmatrix7 的格式一致：空行分隔，带 AUTHOR"""
    c = counts(entries)
    lines = [
        "# NAME: %s" % name,
        "",
        "# AUTHOR: haoyunlai888888",
        "",
        "# REPO: %s" % REPO,
        "",
        "# UPDATED: %s" % UPDATED,
        "",
    ]
    if style == "qx":
        lines.append("# HOST: %d" % c["DOMAIN"])
        lines.append("")
        lines.append("# HOST-SUFFIX: %d" % c["SUFFIX"])
        lines.append("")
    else:
        lines.append("# DOMAIN: %d" % c["DOMAIN"])
        lines.append("")
        lines.append("# DOMAIN-SUFFIX: %d" % c["SUFFIX"])
        lines.append("")
    if c["IP"]:
        lines.append("# IP-CIDR: %d" % c["IP"])
        lines.append("")
    lines.append("# TOTAL: %d" % c["TOTAL"])
    lines.append("")
    return lines


def surge_lines(name, entries):
    lines = header_lines(name, entries, "surge")
    for kind, val in entries:
        if kind == "DOMAIN":
            lines.append("DOMAIN,%s" % val)
        elif kind == "SUFFIX":
            lines.append("DOMAIN-SUFFIX,%s" % val)
        else:
            lines.append("IP-CIDR,%s,no-resolve" % val)
    lines.append("")
    return "\n".join(lines)


def qx_lines(name, entries):
    lines = header_lines(name, entries, "qx")
    for kind, val in entries:
        if kind == "DOMAIN":
            lines.append("HOST,%s,%s" % (val, name))
        elif kind == "SUFFIX":
            lines.append("HOST-SUFFIX,%s,%s" % (val, name))
        else:
            lines.append("IP-CIDR,%s,%s,no-resolve" % (val, name))
    lines.append("")
    return "\n".join(lines)


def clash_lines(name, entries):
    lines = header_lines(name, entries, "clash")
    lines.append("payload:")
    for kind, val in entries:
        if kind == "DOMAIN":
            lines.append("  - DOMAIN,%s" % val)
        elif kind == "SUFFIX":
            lines.append("  - DOMAIN-SUFFIX,%s" % val)
        else:
            lines.append("  - IP-CIDR,%s,no-resolve" % val)
    lines.append("")
    return "\n".join(lines)


FORMATTERS = {"surge": surge_lines, "qx": qx_lines, "clash": clash_lines}


def all_rules():
    """合并 merged_rules.py 的大列表和手写列表"""
    data = {}
    for name, entries in MERGED.items():
        data[name] = normalize(entries)
    for name, entries in RULES.items():
        data[name] = normalize(entries)
    data["AdBlock"] = normalize(ADBLOCK)
    return data


def order_names(data):
    names = sorted(data.keys(),
                   key=lambda n: (0 if n in MERGED else 1, n))
    order = [n for n in names if n not in
             ("Telegram", "Google", "Streaming", "AdBlock")]
    order += ["Telegram", "Google", "Streaming", "AdBlock"]
    return order


def stats_table(entries, style):
    """各类型规则统计表，照 blackmatrix7 的 per-service README"""
    c = counts(entries)
    if style == "qx":
        rows = [("HOST", c["DOMAIN"]), ("HOST-SUFFIX", c["SUFFIX"])]
    else:
        rows = [("DOMAIN", c["DOMAIN"]), ("DOMAIN-SUFFIX", c["SUFFIX"])]
    if c["IP"]:
        rows.append(("IP-CIDR", c["IP"]))
    rows.append(("TOTAL", c["TOTAL"]))
    lines = ["| 类型 | 数量(条) |", "| ---- | ---- |"]
    for k, v in rows:
        lines.append("| %s | %d |" % (k, v))
    return lines


def usage_lines(app, name, ext):
    """每个软件的导入说明"""
    if app == "Clash":
        return [
            "- %s.%s，请使用 rule-providers。" % (name, ext),
        ]
    if app == "QuantumultX":
        return [
            "- %s.%s，请使用 RULE-SET，文件内已带策略名。" % (name, ext),
        ]
    return [
        "- %s.%s，请使用 RULE-SET。" % (name, ext),
    ]


def gen_service_readme(app, app_label, name, ext, fmt, entries):
    """每个规则集自己的 README，照 blackmatrix7 的 per-service README：
    标题、统计表、使用说明、规则链接（裸链接，长按就能复制）"""
    raw_url = "%s/rule/%s/%s/%s.%s" % (RAW, app, name, name, ext)
    lines = []
    lines.append("# %s" % name)
    lines.append("")
    lines.append("## 规则统计")
    lines.append("")
    lines.append("最后更新时间：%s" % UPDATED)
    lines.append("")
    lines.append("各类型规则统计：")
    lines.append("")
    lines.extend(stats_table(entries, fmt))
    lines.append("")
    lines.append("## %s" % app_label)
    lines.append("")
    lines.append("#### 使用说明")
    lines.append("")
    lines.extend(usage_lines(app, name, ext))
    lines.append("")
    lines.append("#### 配置建议")
    lines.append("")
    lines.append("- %s.%s 单独使用。" % (name, ext))
    lines.append("")
    lines.append("#### 规则链接")
    lines.append("")
    lines.append(raw_url)
    lines.append("")
    return "\n".join(lines)


def gen_readme(data, order):
    """主 README：只留标题、规则目录链接和一张表，表里的名字都是链接"""
    lines = []
    lines.append("# Rules")
    lines.append("")
    lines.append("## 规则")
    lines.append("")
    lines.append("分流规则")
    lines.append("")
    lines.append("%s/tree/main/rule" % REPO)
    lines.append("")
    lines.append("## 配置模板")
    lines.append("")
    lines.append("Surge 配置（已引用全部规则集，导入后把 [Proxy] 换成你自己的节点）：")
    lines.append("")
    lines.append("%s/config/Surge.conf" % RAW)
    lines.append("")
    lines.append("## 规则集")
    lines.append("")
    lines.append("| 规则集 | Surge | Shadowrocket | Loon | Quantumult X | Clash |")
    lines.append("| --- | --- | --- | --- | --- | --- |")
    for n in order:
        cells = []
        for app, ext, fmt, label in APPS:
            url = "%s/rule/%s/%s/%s.%s" % (RAW, app, n, n, ext)
            cells.append("[%s.%s](%s)" % (n, ext, url))
        folder = "%s/tree/main/rule/Shadowrocket/%s" % (REPO, n)
        cells.insert(0, "[%s](%s)" % (n, folder))
        lines.append("| %s |" % " | ".join(cells))
    lines.append("")
    lines.append("## 自己改规则")
    lines.append("")
    lines.append("域名列表在两个地方：`merged_rules.py`（v2fly 合并来的大列表，用 `sources/merge.py` 重新生成）和 `generate.py` 里的 `RULES`（手写的小列表）。")
    lines.append("")
    lines.append("1. 改域名列表")
    lines.append("2. 运行 `python3 generate.py`，`rule/` 下的文件和 README 会自动重新生成")
    lines.append("3. 提交推送，各个客户端按上面写的更新间隔自动拉新规则")
    lines.append("")
    return "\n".join(lines)


def gen_surge_config(data, order):
    """Surge 配置模板：引用本仓库的规则集，分组走不同的策略组"""
    ai = [n for n in order if n not in
          ("Telegram", "Google", "Streaming", "AdBlock")]
    lines = []
    lines.append("# Surge 配置模板")
    lines.append("#")
    lines.append("# 规则集来自本仓库：%s" % REPO)
    lines.append("# 配置地址：%s/config/Surge.conf" % RAW)
    lines.append("#")
    lines.append("# 使用方法：")
    lines.append("# 1. 把 [Proxy] 一段换成你自己的节点，或导入订阅（节点会自动出现）")
    lines.append("# 2. 其他不用动；想换策略组，在 [Proxy Group] 里改")
    lines.append("")
    lines.append("[General]")
    lines.append("loglevel = notify")
    lines.append("ipv6 = false")
    lines.append("skip-proxy = 192.168.0.0/16, 10.0.0.0/8, 172.16.0.0/12, localhost, *.local, *.crashlytics.com")
    lines.append("bypass-system = true")
    lines.append("dns-server = 119.29.29.29, 223.5.5.5")
    lines.append("")
    lines.append("[Proxy]")
    lines.append("# 在这里填你的节点，例如：")
    lines.append("# 香港节点 = vmess, 1.2.3.4, 443, username=xxx, ws=true, tls=true")
    lines.append("# 也可以直接导入订阅，节点会自动出现在这里")
    lines.append("")
    lines.append("[Proxy Group]")
    lines.append("PROXY = select, DIRECT")
    lines.append("AI = select, PROXY, DIRECT")
    lines.append("Streaming = select, PROXY, DIRECT")
    lines.append("Telegram = select, PROXY, DIRECT")
    lines.append("Google = select, PROXY, DIRECT")
    lines.append("")
    lines.append("[Rule]")
    lines.append("# AI 服务")
    for n in ai:
        lines.append("RULE-SET,%s/rule/Surge/%s/%s.list,AI" % (RAW, n, n))
    lines.append("")
    lines.append("# Telegram")
    lines.append("RULE-SET,%s/rule/Surge/Telegram/Telegram.list,Telegram" % RAW)
    lines.append("")
    lines.append("# Google")
    lines.append("RULE-SET,%s/rule/Surge/Google/Google.list,Google" % RAW)
    lines.append("")
    lines.append("# 流媒体")
    lines.append("RULE-SET,%s/rule/Surge/Streaming/Streaming.list,Streaming" % RAW)
    lines.append("")
    lines.append("# 去广告")
    lines.append("RULE-SET,%s/rule/Surge/AdBlock/AdBlock.list,REJECT" % RAW)
    lines.append("")
    lines.append("# 兜底")
    lines.append("GEOIP,CN,DIRECT")
    lines.append("FINAL,PROXY")
    lines.append("")
    return "\n".join(lines)


def main():
    data = all_rules()
    order = order_names(data)
    # 先清掉旧的扁平结构
    for folder in ("Surge", "Shadowrocket", "Loon", "QuantumultX",
                   "Clash"):
        old = os.path.join(BASE, folder)
        if os.path.isdir(old):
            import shutil
            shutil.rmtree(old)
    total_files = 0
    total_readmes = 0
    for name, entries in data.items():
        for app, ext, fmt, label in APPS:
            d = os.path.join(BASE, "rule", app, name)
            os.makedirs(d, exist_ok=True)
            path = os.path.join(d, "%s.%s" % (name, ext))
            with open(path, "w", encoding="utf-8") as f:
                f.write(FORMATTERS[fmt](name, entries))
            total_files += 1
            readme = os.path.join(d, "README.md")
            with open(readme, "w", encoding="utf-8") as f:
                f.write(gen_service_readme(app, label, name, ext,
                                           fmt, entries))
            total_readmes += 1
    with open(os.path.join(BASE, "README.md"), "w", encoding="utf-8") as f:
        f.write(gen_readme(data, order))
    cfg_dir = os.path.join(BASE, "config")
    os.makedirs(cfg_dir, exist_ok=True)
    with open(os.path.join(cfg_dir, "Surge.conf"), "w", encoding="utf-8") as f:
        f.write(gen_surge_config(data, order))
    total_rules = sum(len(v) for v in data.values())
    print("规则集：%d 个，共 %d 条" % (len(data), total_rules))
    print("文件：%d 个规则文件 + %d 个规则集 README + 主 README.md + config/Surge.conf"
          % (total_files, total_readmes))
    for name in sorted(data):
        c = counts(data[name])
        print("  %-12s TOTAL %d (DOMAIN %d / SUFFIX %d / IP %d)" % (
            name, c["TOTAL"], c["DOMAIN"], c["SUFFIX"], c["IP"]))


if __name__ == "__main__":
    main()
