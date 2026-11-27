#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""自用代理分流规则集生成器。
规则直接复制 luestr 那边的（他家的更准、更精简），只取需要的 12 个服务，
转成 5 个软件的格式。kelee.one（ShuntRules 的规则文件站）被 Cloudflare 拦了，
直接下不了，所以来源是他索引的 yuumimi/rules（GitHub raw 能直接下）：
- yuumimi Loon 文件当标准来源（DOMAIN-SUFFIX / DOMAIN 写法）
- Gemini：yuumimi 里没有 gemini 分类，用 v2fly 的 google-deepmind
- Muse：luestr 那边没有，用仓库里已精简过的 MetaAI（194 条）
- 微软邮箱：只取 microsoft.txt 里的邮箱域名（不过滤就是整个微软全家桶 641 条）
- X：twitter + x 两个分类合并去重

目录结构照 blackmatrix7 的做法：
  rule/<软件>/<规则集>/<规则集>.list（或 .yaml）+ README.md
Surge 配置模板在 config/Surge.conf，只放本地，不推上 GitHub。
"""
import os
from datetime import datetime
from zoneinfo import ZoneInfo

from merged_rules import MERGED  # 只用里面的 MetaAI（给 Muse 用）

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "sources", "luestr")
REPO = "https://github.com/haoyunlai888888/Rules"
RAW = "https://raw.githubusercontent.com/haoyunlai888888/Rules/main"
UPDATED = datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y-%m-%d %H:%M:%S")

# 12 个服务，按用户要的顺序
ORDER = ["Telegram", "TikTok", "X", "YouTube", "Google", "GitHub",
         "MicrosoftMail", "Claude", "ChatGPT", "Gemini", "Grok", "Muse"]

DESCRIPTIONS = {
    "Telegram": "Telegram",
    "TikTok": "TikTok",
    "X": "X (Twitter)",
    "YouTube": "YouTube",
    "Google": "Google",
    "GitHub": "GitHub",
    "MicrosoftMail": "微软邮箱 (Outlook / Hotmail)",
    "Claude": "Claude",
    "ChatGPT": "ChatGPT",
    "Gemini": "Gemini",
    "Grok": "Grok (xAI)",
    "Muse": "Muse (Meta AI)",
}

# 服务名 -> yuumimi 分类（Loon 文件）。X 合并 twitter + x。
SERVICES = {
    "Telegram": ["telegram"],
    "TikTok": ["tiktok"],
    "X": ["twitter", "x"],
    "YouTube": ["youtube"],
    "Google": ["google"],
    "GitHub": ["github"],
    "MicrosoftMail": ["microsoft"],  # 再过滤，只留邮箱域名
    "Claude": ["anthropic"],
    "ChatGPT": ["openai"],
    "Grok": ["xai"],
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

# 微软邮箱只留这些基础域名及其子域名（不用子串匹配，避免
# renovacionoffice.com、xboxlive.com 这类蹭名字的垃圾域名混进来）
MAIL_BASES = ("outlook.com", "outlook.cn", "hotmail.com", "hotmail.co",
              "hotmail.eu", "hotmail.net", "hotmail.org", "hotmail",
              "live.com", "live.com.au", "office.com", "office365.com",
              "office365.cn", "office365-net.cn", "microsoft.com",
              "mymicrosoft.com", "s-microsoft.com", "msn.com", "s-msn.com")


def parse_yuumimi_loon(path):
    """yuumimi Loon 文件：DOMAIN-SUFFIX,xxx / DOMAIN,xxx"""
    suffix, exact = set(), set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            if s.startswith("DOMAIN-SUFFIX,"):
                suffix.add(s.split(",", 1)[1].strip())
            elif s.startswith("DOMAIN,"):
                exact.add(s.split(",", 1)[1].strip())
    return suffix, exact


def parse_v2fly(path):
    """v2fly 原始文件：裸域名=后缀，full:xxx=精确域名，include: 跳过"""
    suffix, exact = set(), set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#") or s.startswith("include:"):
                continue
            if s.startswith("full:"):
                exact.add(s[5:])
            elif s.startswith("keyword:") or s.startswith("regexp:"):
                continue
            elif "@" in s:  # 带标签的（@ads 之类）不要
                continue
            else:
                suffix.add(s)
    return suffix, exact


def is_mail_domain(d):
    d = d.lower()
    return any(d == b or d.endswith("." + b) for b in MAIL_BASES)


def prune(suffixes, exacts):
    """去重：精确域名被后缀覆盖的删，窄后缀被宽后缀覆盖的删"""
    exacts = {e for e in exacts
              if not any(e == s or e.endswith("." + s) for s in suffixes)}
    keep = set()
    for s in sorted(suffixes, key=len):
        if not any(s == k or s.endswith("." + k) for k in keep):
            keep.add(s)
    return keep, exacts


def load_service(name):
    """返回 (suffix set, exact set)"""
    if name == "Gemini":
        s, e = parse_v2fly(os.path.join(SRC, "v2fly", "google-deepmind"))
        return prune(s, e)
    if name == "Muse":
        suffix, exact = set(), set()
        for kind, val in MERGED["MetaAI"]:
            (suffix if kind == "SUFFIX" else exact).add(val)
        return prune(suffix, exact)
    suffix, exact = set(), set()
    for cat in SERVICES[name]:
        s, e = parse_yuumimi_loon(
            os.path.join(SRC, "yuumimi-loon", cat + ".txt"))
        suffix |= s
        exact |= e
    if name == "MicrosoftMail":
        suffix = {d for d in suffix if is_mail_domain(d)}
        exact = {d for d in exact if is_mail_domain(d)}
    return prune(suffix, exact)


def normalize(suffix, exact):
    """统一成 (kind, value) 列表并排序：kind 是 SUFFIX / DOMAIN"""
    out = [("SUFFIX", v) for v in suffix] + [("DOMAIN", v) for v in exact]
    order = {"DOMAIN": 0, "SUFFIX": 1}
    out.sort(key=lambda kv: (order[kv[0]], kv[1]))
    return out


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
            lines.append('  - "%s"' % val)
        elif kind == "SUFFIX":
            lines.append('  - "+.%s"' % val)
        else:
            lines.append("  - IP-CIDR,%s,no-resolve" % val)
    lines.append("")
    return "\n".join(lines)


FORMATTERS = {"surge": surge_lines, "qx": qx_lines, "clash": clash_lines}


def all_rules():
    """12 个服务，返回 {服务名: [(kind, value), ...]}"""
    data = {}
    for name in ORDER:
        suffix, exact = load_service(name)
        data[name] = normalize(suffix, exact)
    return data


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
    lines.append("配置只放本地，不推上 GitHub。")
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
    lines.append("## 规则来源")
    lines.append("")
    lines.append("规则直接复制 luestr 那边的（ShuntRules + ProxyResource 索引的 yuumimi/rules），只取需要的 12 个服务。")
    lines.append("")
    lines.append("## 自己改规则")
    lines.append("")
    lines.append("域名列表在 `sources/luestr/`（yuumimi Loon 文件 + v2fly 的 google-deepmind，Muse 用 `merged_rules.py` 里的 MetaAI）。")
    lines.append("")
    lines.append("1. 改域名列表")
    lines.append("2. 运行 `python3 generate.py`，`rule/` 下的文件和 README 会自动重新生成")
    lines.append("3. 提交推送，各个客户端按上面写的更新间隔自动拉新规则")
    lines.append("")
    return "\n".join(lines)


def gen_surge_config(data, order):
    """Surge 配置模板：引用本仓库的规则集。
    写法参考 Rabbit-Spec（深巷有喵）和 Lucky 的官方推荐配置：
    中文策略组名、按国家分的 smart 节点组、订阅走 policy-path、
    完整的 [General]、Google cn 跳转 + MITM。
    只放本地，不推上 GitHub。"""
    ai = ["Claude", "ChatGPT", "Gemini", "Grok", "Muse"]
    streaming = ["YouTube", "TikTok"]
    lines = []
    lines.append("# Surge 配置模板")
    lines.append("#")
    lines.append("# 规则集来自本仓库：%s" % REPO)
    lines.append("# 注意：这个配置文件只放本地，不推上 GitHub")
    lines.append("#")
    lines.append("# 使用方法：")
    lines.append("# 1. 把下面「我的节点」里的 policy-path= 后面换成你的 Surge 格式订阅链接")
    lines.append("#    （机场后台复制 Surge / Surfboard 格式的订阅，不要用 Clash 订阅，")
    lines.append("#    policy-path 只认 Surge 配置里的 [Proxy] 或策略列表）")
    lines.append("# 2. 其他不用动；想换策略组，在 [Proxy Group] 里改")
    lines.append("")
    lines.append("[General]")
    lines.append("loglevel = notify")
    lines.append("show-error-page-for-reject = true")
    lines.append("allow-wifi-access = false")
    lines.append("all-hybrid = false")
    lines.append("ipv6 = false")
    lines.append("test-timeout = 5")
    lines.append("internet-test-url = http://connectivitycheck.platform.hicloud.com/generate_204")
    lines.append("proxy-test-url = http://cp.cloudflare.com/generate_204")
    lines.append("exclude-simple-hostnames = true")
    lines.append("dns-server = system, 223.5.5.5, 119.29.29.29")
    lines.append("hijack-dns = 8.8.8.8:53, 8.8.4.4:53")
    lines.append("read-etc-hosts = true")
    lines.append("skip-proxy = 127.0.0.0/8, 192.168.0.0/16, 10.0.0.0/8, 172.16.0.0/12, 100.64.0.0/10, localhost, *.local, captive.apple.com")
    lines.append("always-real-ip = *.msftncsi.com, *.msftconnecttest.com, *.srv.nintendo.net, *.stun.playstation.net, xbox.*.microsoft.com, *.xboxlive.com, *.battlenet.com.cn, *.battlenet.com, *.blzstatic.cn, *.battle.net, *.turn.twilio.com, *.stun.twilio.com")
    lines.append("geoip-maxmind-url = https://github.com/Hackl0us/GeoIP2-CN/raw/release/Country.mmdb")
    lines.append("disable-geoip-db-auto-update = true")
    lines.append("udp-policy-not-supported-behaviour = reject")
    lines.append("use-local-host-item-for-proxy = true")
    lines.append("")
    lines.append("[Proxy Group]")
    lines.append("节点选择 = select, 香港节点, 美国节点, 新加坡节点, 日本节点, 韩国节点, 台湾节点, 我的节点")
    lines.append("智能助理 = select, 节点选择, 香港节点, 美国节点, 新加坡节点, 日本节点, 台湾节点")
    lines.append("电报信息 = select, 节点选择, 香港节点, 美国节点, 新加坡节点, 日本节点, 台湾节点")
    lines.append("谷歌服务 = select, 节点选择, 香港节点, 美国节点, 新加坡节点, 日本节点, 台湾节点")
    lines.append("流媒体 = select, 香港节点, 美国节点, 新加坡节点, 日本节点, 台湾节点")
    lines.append("")
    lines.append("# > 按国家分的节点组（自动按节点名里的国旗/地名筛选）")
    lines.append("香港节点 = smart, include-other-group=我的节点, policy-regex-filter=(🇭🇰)|(香港)|(Hong)|(HK)")
    lines.append("美国节点 = smart, include-other-group=我的节点, policy-regex-filter=(🇺🇸)|(美国)|(States)|(US)")
    lines.append("新加坡节点 = smart, include-other-group=我的节点, policy-regex-filter=(🇸🇬)|(新加坡)|(Singapore)|(SG)")
    lines.append("日本节点 = smart, include-other-group=我的节点, policy-regex-filter=(🇯🇵)|(日本)|(Japan)|(JP)")
    lines.append("韩国节点 = smart, include-other-group=我的节点, policy-regex-filter=(🇰🇷)|(韩国)|(Korea)|(\\bKR)")
    lines.append("台湾节点 = smart, include-other-group=我的节点, policy-regex-filter=(🇹🇼)|(台湾)|(Tai)|(TW)")
    lines.append("")
    lines.append("我的节点 = select, policy-path=https://你的Surge格式订阅链接")
    lines.append("")
    lines.append("[Rule]")
    lines.append("# AI 服务")
    for n in ai:
        lines.append("RULE-SET,%s/rule/Surge/%s/%s.list,智能助理" % (RAW, n, n))
    lines.append("")
    lines.append("# Telegram")
    lines.append("RULE-SET,%s/rule/Surge/Telegram/Telegram.list,电报信息" % RAW)
    lines.append("")
    lines.append("# Google")
    lines.append("RULE-SET,%s/rule/Surge/Google/Google.list,谷歌服务" % RAW)
    lines.append("")
    lines.append("# 流媒体")
    for n in streaming:
        lines.append("RULE-SET,%s/rule/Surge/%s/%s.list,流媒体" % (RAW, n, n))
    lines.append("")
    lines.append("# X / GitHub / 微软邮箱")
    for n in ["X", "GitHub", "MicrosoftMail"]:
        lines.append("RULE-SET,%s/rule/Surge/%s/%s.list,节点选择" % (RAW, n, n))
    lines.append("")
    lines.append("# 局域网地址")
    lines.append("RULE-SET,LAN,DIRECT")
    lines.append("")
    lines.append("# 兜底")
    lines.append("GEOIP,CN,DIRECT")
    lines.append("FINAL,节点选择,dns-failed")
    lines.append("")
    lines.append("[Host]")
    lines.append("")
    lines.append("[URL Rewrite]")
    lines.append("# > Redirect Google Search Service")
    lines.append("^https?://(www\\.)?(g|google)\\.cn https://www.google.com 307")
    lines.append("")
    lines.append("[MITM]")
    lines.append("skip-server-cert-verify = true")
    lines.append("tcp-connection = true")
    lines.append("h2 = true")
    lines.append("hostname = google.cn, g.cn, www.google.cn, www.g.cn")
    lines.append("")
    return "\n".join(lines)


def main():
    data = all_rules()
    # 先清掉旧的 rule/（只留备份在 /tmp）
    rule_dir = os.path.join(BASE, "rule")
    if os.path.isdir(rule_dir):
        import shutil
        shutil.rmtree(rule_dir)
    total_files = 0
    total_readmes = 0
    for name in ORDER:
        entries = data[name]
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
        f.write(gen_readme(data, ORDER))
    cfg_dir = os.path.join(BASE, "config")
    os.makedirs(cfg_dir, exist_ok=True)
    with open(os.path.join(cfg_dir, "Surge.conf"), "w", encoding="utf-8") as f:
        f.write(gen_surge_config(data, ORDER))
    total_rules = sum(len(v) for v in data.values())
    print("规则集：%d 个，共 %d 条" % (len(data), total_rules))
    print("文件：%d 个规则文件 + %d 个规则集 README + 主 README.md + config/Surge.conf"
          % (total_files, total_readmes))
    for name in ORDER:
        c = counts(data[name])
        print("  %-15s TOTAL %d (DOMAIN %d / SUFFIX %d / IP %d)" % (
            name, c["TOTAL"], c["DOMAIN"], c["SUFFIX"], c["IP"]))


if __name__ == "__main__":
    main()
