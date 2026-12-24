import urllib.request
from pathlib import Path

SOURCE_DIR = Path("source")
DIST_QX = Path("dist/qx")

QX_MAP = {
    "DOMAIN": "host",
    "DOMAIN-SUFFIX": "host-suffix",
    "DOMAIN-KEYWORD": "host-keyword",
    "IP-CIDR": "ip-cidr",
    "IP-CIDR6": "ip6-cidr",
    "HOST": "host",
    "HOST-SUFFIX": "host-suffix",
    "HOST-KEYWORD": "host-keyword",
}

ACL_BASE = "https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash"

PIPELINE = [
    # 01. 个人定制与内网直连
    ("local", "CustomDirect.list", "全球直连"),
    # 02. 广告拦截
    ("remote", f"{ACL_BASE}/BanAD.list", "广告拦截"),
    ("remote", f"{ACL_BASE}/BanProgramAD.list", "广告拦截"),
    # 03. AI 细分
    ("local", "OpenAI.list", "OpenAI"),
    ("local", "Gemini.list", "Gemini"),
    ("local", "Muse.list", "Muse"),
    ("local", "AI_Other.list", "Ai平台"),
    # 04. 常用服务
    ("remote", f"{ACL_BASE}/Ruleset/Telegram.list", "电报消息"),
    ("remote", f"{ACL_BASE}/Ruleset/YouTube.list", "油管视频"),
    ("remote", f"{ACL_BASE}/Ruleset/Netflix.list", "国外媒体"),
    ("remote", f"{ACL_BASE}/Ruleset/Bahamut.list", "国外媒体"),
    ("remote", f"{ACL_BASE}/ProxyMedia.list", "国外媒体"),
    ("remote", f"{ACL_BASE}/Ruleset/Epic.list", "游戏平台"),
    ("remote", f"{ACL_BASE}/Ruleset/Origin.list", "游戏平台"),
    ("remote", f"{ACL_BASE}/Ruleset/Sony.list", "游戏平台"),
    ("remote", f"{ACL_BASE}/Ruleset/Steam.list", "游戏平台"),
    ("remote", f"{ACL_BASE}/Ruleset/Nintendo.list", "游戏平台"),
    # APNs 推送（排在 Apple.list 之前，避免被苹果直连覆盖）
    ("local", "APNs.list", "节点选择"),
    ("remote", f"{ACL_BASE}/Ruleset/Apple.list", "苹果服务"),
    ("remote", f"{ACL_BASE}/Ruleset/Bing.list", "微软服务"),
    ("remote", f"{ACL_BASE}/Ruleset/OneDrive.list", "微软服务"),
    ("remote", f"{ACL_BASE}/Ruleset/Microsoft.list", "微软服务"),
    # 05. 通用海外代理
    ("remote", f"{ACL_BASE}/Ruleset/GoogleFCM.list", "节点选择"),
    ("remote", f"{ACL_BASE}/ProxyGFWlist.list", "节点选择"),
    # 06. 国内直连与白名单
    ("remote", f"{ACL_BASE}/LocalAreaNetwork.list", "全球直连"),
    ("remote", f"{ACL_BASE}/UnBan.list", "全球直连"),
    ("remote", f"{ACL_BASE}/Ruleset/GoogleCN.list", "全球直连"),
    ("remote", f"{ACL_BASE}/Ruleset/SteamCN.list", "全球直连"),
    ("remote", f"{ACL_BASE}/Ruleset/NetEaseMusic.list", "全球直连"),
    ("remote", f"{ACL_BASE}/Ruleset/Bilibili.list", "全球直连"),
    ("remote", f"{ACL_BASE}/ChinaMedia.list", "全球直连"),
    ("remote", f"{ACL_BASE}/ChinaDomain.list", "全球直连"),
    ("remote", f"{ACL_BASE}/ChinaCompanyIp.list", "全球直连"),
    ("remote", f"{ACL_BASE}/Download.list", "全球直连"),
]

def fetch_lines(kind: str, target: str) -> list[str]:
    if kind == "local":
        p = SOURCE_DIR / target
        return p.read_text(encoding="utf-8").splitlines() if p.exists() else []
    req = urllib.request.Request(target, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="ignore").splitlines()

def build():
    DIST_QX.mkdir(parents=True, exist_ok=True)
    seen = set()
    qx_output = ["# Auto-generated single ruleset for Quantumult X"]

    for kind, target, policy in PIPELINE:
        label = target.split("/")[-1]
        section_lines = []
        for raw in fetch_lines(kind, target):
            line = raw.strip()
            if not line or line.startswith("#") or line.startswith(";"):
                continue
            parts = [p.strip() for p in line.split(",")]
            if len(parts) < 2:
                continue
            rule_type = parts[0].upper()
            value = parts[1]
            if rule_type not in QX_MAP:
                continue
            qx_type = QX_MAP[rule_type]
            key = (qx_type, value.lower())
            if key in seen:
                continue
            seen.add(key)
            section_lines.append(f"{qx_type}, {value}, {policy}")

        qx_output.append(f"\n# === {label} -> {policy} ({len(section_lines)}) ===")
        qx_output.extend(section_lines)

    qx_output.append("\n# === GeoIP 兜底 ===")
    qx_output.append("geoip, cn, 全球直连")

    (DIST_QX / "AllRules.list").write_text("\n".join(qx_output) + "\n", encoding="utf-8")

if __name__ == "__main__":
    build()
