from pathlib import Path

SOURCE_DIR = Path("source")
DIST_SURGE = Path("dist/surge")
DIST_QX = Path("dist/qx")
DIST_CLASH = Path("dist/clash")

QX_MAP = {
    "DOMAIN": "host",
    "DOMAIN-SUFFIX": "host-suffix",
    "DOMAIN-KEYWORD": "host-keyword",
    "IP-CIDR": "ip-cidr",
    "IP-CIDR6": "ip6-cidr",
}

def convert_all():
    for d in (DIST_SURGE, DIST_QX, DIST_CLASH):
        d.mkdir(parents=True, exist_ok=True)

    for src_file in sorted(SOURCE_DIR.glob("*.list")):
        name = src_file.stem
        surge_lines, qx_lines, clash_lines = [], [], []

        for raw in src_file.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue

            parts = [p.strip() for p in line.split(",")]
            rule_type = parts[0].upper()
            value = parts[1]
            extra = parts[2:]

            # 1. Surge & Shadowrocket
            surge_lines.append(",".join([rule_type, value] + extra))

            # 2. Quantumult X (远程分流无需策略组与 no-resolve)
            if rule_type in QX_MAP:
                qx_lines.append(f"{QX_MAP[rule_type]}, {value}")

            # 3. Clash (Mihomo classical YAML)
            clash_rule = ",".join([rule_type, value] + extra)
            clash_lines.append(f"  - '{clash_rule}'")

        (DIST_SURGE / f"{name}.list").write_text("\n".join(surge_lines) + "\n", encoding="utf-8")
        (DIST_QX / f"{name}.list").write_text("\n".join(qx_lines) + "\n", encoding="utf-8")
        (DIST_CLASH / f"{name}.yaml").write_text("payload:\n" + "\n".join(clash_lines) + "\n", encoding="utf-8")

if __name__ == "__main__":
    convert_all()
