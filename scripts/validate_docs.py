#!/usr/bin/env python3
"""Validate catalogs, JSON, YAML, and the documentation constraints."""

from __future__ import annotations

import ipaddress
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]

LAB_SUBNETS = {
    "10.20.10.0/24": "MGMT",
    "10.20.20.0/24": "SERVERS",
    "10.20.30.0/24": "OFFICE",
    "10.20.40.0/24": "SCANNERS",
    "10.20.50.0/24": "CORP-WIFI",
    "10.20.60.0/24": "GUEST",
    "10.20.70.0/24": "CCTV",
    "10.20.80.0/24": "PRINTERS",
    "10.20.90.0/24": "VOIP",
    "10.20.100.0/24": "DMZ",
    "10.20.1.0/30": "WH-TRANSIT",
    "10.200.0.0/24": "VPN",
    "172.16.1.0/24": "LAB-ISP",
}

ALLOWED_PUBLIC_HOSTS = {
    ipaddress.ip_address("1.1.1.1"),
    ipaddress.ip_address("1.0.0.1"),
    ipaddress.ip_address("9.9.9.9"),
    ipaddress.ip_address("255.255.255.0"),
    ipaddress.ip_address("255.255.255.128"),
    ipaddress.ip_address("255.255.255.192"),
    ipaddress.ip_address("255.255.255.240"),
    ipaddress.ip_address("255.255.255.248"),
    ipaddress.ip_address("255.255.255.252"),
    ipaddress.ip_address("255.255.255.255"),
}

FORBIDDEN_WORDS = (
    "passionate",
    "leverage",
    "synergy",
    "internship",
    "candidate",
    "job-hunt",
    "job hunt",
    "tmx",
)
EMOJI = re.compile(
    "[\U0001F300-\U0001FAFF\U00002700-\U000027BF\U00002600-\U000026FF]",
)
IPV4 = re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:/\d{1,2})?\b")
SECRET_ASSIGN = re.compile(
    r"(?i)\b(password|passwd|secret|api[_-]?key|private[_-]?key|client_secret)\b\s*[:=]\s*([^\s#]+)"
)

ERRORS: list[str] = []


def err(message: str) -> None:
    ERRORS.append(message)


def load_yaml(path: Path) -> dict:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        err(f"{path.relative_to(ROOT)}: YAML parse error: {exc}")
        return {}
    if not isinstance(data, dict):
        err(f"{path.relative_to(ROOT)}: expected a mapping at the top")
        return {}
    return data


def in_docs_space(ip: ipaddress.IPv4Address | ipaddress.IPv4Network) -> bool:
    if isinstance(ip, ipaddress.IPv4Address):
        if ip in ALLOWED_PUBLIC_HOSTS:
            return True
        if ip.is_private or ip.is_loopback or ip.is_unspecified or ip.is_reserved:
            return True
        networks = [
            ipaddress.ip_network("192.0.2.0/24"),
            ipaddress.ip_network("198.51.100.0/24"),
            ipaddress.ip_network("203.0.113.0/24"),
        ]
        return any(ip in network for network in networks)
    documentation = [
        ipaddress.ip_network("192.0.2.0/24"),
        ipaddress.ip_network("198.51.100.0/24"),
        ipaddress.ip_network("203.0.113.0/24"),
        ipaddress.ip_network("10.0.0.0/8"),
        ipaddress.ip_network("172.16.0.0/12"),
        ipaddress.ip_network("192.168.0.0/16"),
    ]
    return any(ip.subnet_of(network) or ip == network for network in documentation)


def check_ip_plan(plan: dict) -> list[ipaddress.IPv4Network]:
    subnets = plan.get("subnets") or []
    seen: dict[str, ipaddress.IPv4Network] = {}
    networks: list[ipaddress.IPv4Network] = []
    for row in subnets:
        cidr = row.get("cidr")
        try:
            network = ipaddress.ip_network(cidr, strict=True)
        except (TypeError, ValueError) as exc:
            err(f"ip-plan subnet {cidr}: {exc}")
            continue
        if not isinstance(network, ipaddress.IPv4Network):
            err(f"ip-plan subnet {cidr}: IPv4 only")
            continue
        if not in_docs_space(network):
            err(f"ip-plan subnet {cidr}: outside RFC 1918 and RFC 5737")
        if cidr in seen:
            err(f"ip-plan duplicate subnet {cidr}")
        seen[cidr] = network
        networks.append(network)
        gateway = row.get("gateway")
        if gateway:
            try:
                gw = ipaddress.ip_address(gateway)
            except ValueError as exc:
                err(f"ip-plan gateway {gateway}: {exc}")
            else:
                if gw not in network:
                    err(f"ip-plan gateway {gateway} is outside {cidr}")
    for cidr, name in LAB_SUBNETS.items():
        row = next((item for item in subnets if item.get("cidr") == cidr), None)
        if row is None:
            err(f"warehouse lab subnet missing: {cidr} ({name})")
        elif row.get("name") != name:
            err(f"warehouse lab subnet {cidr} is named {row.get('name')}, expected {name}")

    allocated = [ipaddress.ip_network(row["cidr"]) for row in subnets if row.get("status") == "allocated"]
    reserved = [ipaddress.ip_network(row["cidr"]) for row in subnets if row.get("status") == "reserved"]
    documentation = [ipaddress.ip_network(row["cidr"]) for row in subnets if row.get("status") == "documentation"]
    comparable = allocated + reserved
    for index, left in enumerate(comparable):
        for right in comparable[index + 1 :]:
            if left.overlaps(right):
                err(f"ip-plan overlap: {left} and {right}")
    for left in allocated + reserved:
        for right in documentation:
            if left.overlaps(right):
                err(f"ip-plan overlap with documentation range: {left} and {right}")

    addresses: dict[str, str] = {}
    for host in plan.get("hosts") or []:
        name = host.get("name")
        for address in host.get("addresses") or []:
            try:
                ip = ipaddress.ip_address(address)
            except ValueError as exc:
                err(f"host {name} address {address}: {exc}")
                continue
            if not in_docs_space(ip):
                err(f"host {name} address {address}: outside the allowed ranges")
            owners = [net for net in networks if ip in net]
            if len(owners) != 1:
                err(f"host {name} address {address} matches {len(owners)} subnets")
            if address in addresses:
                err(f"address {address} is on both {addresses[address]} and {name}")
            addresses[address] = name
    return networks


def check_risks(register: dict) -> None:
    seen = set()
    for risk in register.get("risks") or []:
        rid = risk.get("id")
        if rid in seen:
            err(f"duplicate risk {rid}")
        seen.add(rid)
        likelihood = risk.get("likelihood")
        impact = risk.get("impact")
        if not isinstance(likelihood, int) or not 1 <= likelihood <= 5:
            err(f"{rid}: likelihood must be an integer from 1 to 5")
        if not isinstance(impact, int) or not 1 <= impact <= 5:
            err(f"{rid}: impact must be an integer from 1 to 5")
        for field in ("threat", "treatment", "control", "residual", "owner", "asset"):
            if not risk.get(field):
                err(f"{rid}: missing {field}")


def check_firewall(policy: dict) -> None:
    seen = set()
    actions = {"allow", "deny", "no-route"}
    phases = {"lab", "target", "both"}
    for rule in policy.get("rules") or []:
        rid = rule.get("id")
        if rid in seen:
            err(f"duplicate firewall rule {rid}")
        seen.add(rid)
        if rule.get("action") not in actions:
            err(f"{rid}: action must be allow, deny, or no-route")
        if rule.get("phase") not in phases:
            err(f"{rid}: phase must be lab, target, or both")
        for field in ("site", "source", "destination", "service", "reason"):
            if not rule.get(field):
                err(f"{rid}: missing {field}")
        if not isinstance(rule.get("log"), bool):
            err(f"{rid}: log must be true or false")


def check_assets(assets: dict, risks: dict) -> None:
    ids = set()
    classes = set(assets.get("classes") or [])
    for asset in assets.get("assets") or []:
        aid = asset.get("id")
        if aid in ids:
            err(f"duplicate asset {aid}")
        ids.add(aid)
        if asset.get("classification") not in classes:
            err(f"{aid}: classification is not in {sorted(classes)}")
    for risk in risks.get("risks") or []:
        if risk.get("asset") not in ids:
            err(f"{risk.get('id')} references unknown asset {risk.get('asset')}")


def check_bom(bom: dict) -> None:
    seen = set()
    for item in bom.get("items") or []:
        iid = item.get("id")
        if iid in seen:
            err(f"duplicate BOM id {iid}")
        seen.add(iid)
        for field in ("role", "product_class", "examples"):
            if not item.get(field):
                err(f"{iid}: missing {field}")
        for field in ("lab_quantity", "target_quantity"):
            value = item.get(field)
            if not isinstance(value, int) or value < 0:
                err(f"{iid}: {field} must be a non-negative integer")


def mentioned(path: Path, token: str) -> bool:
    return token in path.read_text(encoding="utf-8")


def check_mentions(plan: dict, assets: dict, risks: dict, bom: dict, policy: dict) -> None:
    ip_doc = ROOT / "docs" / "network" / "ip-plan-and-routing.md"
    asset_doc = ROOT / "docs" / "02-assets-classification-risk.md"
    risk_doc = asset_doc
    bom_doc = ROOT / "docs" / "infrastructure" / "bill-of-materials.md"
    fw_doc = ROOT / "docs" / "network" / "firewall-policy.md"
    for row in plan.get("subnets") or []:
        if not mentioned(ip_doc, row["cidr"]):
            err(f"subnet {row['cidr']} is missing from {ip_doc.relative_to(ROOT)}")
    for asset in assets.get("assets") or []:
        if not mentioned(asset_doc, asset["id"]):
            err(f"asset {asset['id']} is missing from the asset document")
    for risk in risks.get("risks") or []:
        if not mentioned(risk_doc, risk["id"]):
            err(f"risk {risk['id']} is missing from the risk document")
    for item in bom.get("items") or []:
        if not mentioned(bom_doc, item["id"]):
            err(f"BOM {item['id']} is missing from the bill of materials")
    for rule in policy.get("rules") or []:
        if not mentioned(fw_doc, rule["id"]):
            err(f"firewall rule {rule['id']} is missing from the policy document")


def check_json_files() -> None:
    workbook = ROOT / "docs" / "soc" / "sentinel-workbook.json"
    try:
        data = json.loads(workbook.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        err(f"sentinel workbook: {exc}")
        return
    if data.get("version") != "Notebook/1.0":
        err("sentinel workbook: version must be Notebook/1.0")
    items = data.get("items")
    if not isinstance(items, list) or not items:
        err("sentinel workbook: items must be a non-empty list")
    ndjson = ROOT / "docs" / "soc" / "wazuh-dashboard.ndjson"
    lines = [line for line in ndjson.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not lines:
        err("wazuh dashboard export is empty")
    for index, line in enumerate(lines, start=1):
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            err(f"wazuh dashboard line {index}: {exc}")
            continue
        if "type" not in obj or "id" not in obj:
            err(f"wazuh dashboard line {index}: missing type or id")
    for path in sorted((ROOT / "docs" / "soc" / "kql").glob("*.kql")):
        text = path.read_text(encoding="utf-8")
        if "SAMPLE" not in text and "sample" not in text.lower():
            # Queries are templates. They must say they are not a measured result.
            if "not a measured" not in text.lower() and "no measured" not in text.lower():
                err(f"{path.relative_to(ROOT)}: label the query as a template, not a result")


def check_dashboard() -> None:
    html = (ROOT / "docs" / "soc" / "dashboard.html").read_text(encoding="utf-8")
    if "SAMPLE DATA" not in html:
        err("dashboard.html must contain the SAMPLE DATA label")
    if EMOJI.search(html):
        err("dashboard.html contains an emoji")


def check_prose() -> None:
    files = list(ROOT.rglob("*"))
    for path in files:
        if not path.is_file():
            continue
        if any(part in {".git", "node_modules", "__pycache__"} for part in path.parts):
            continue
        if path.suffix.lower() not in {".md", ".html", ".yaml", ".yml", ".kql", ".json", ".py", ".svg", ".ndjson"}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        lowered = text.lower()
        if path.name != "validate_docs.py":
            for word in FORBIDDEN_WORDS:
                if word in lowered:
                    err(f"{path.relative_to(ROOT)}: contains forbidden word '{word}'")
        if EMOJI.search(text):
            err(f"{path.relative_to(ROOT)}: contains an emoji")
        if path.name != "validate_docs.py":
            title_near = r"(?i)zagros.{0,80}(security engineer|soc analyst|pentester|penetration tester)"
            title_rev = r"(?i)(security engineer|soc analyst|pentester|penetration tester).{0,80}zagros"
            if re.search(title_near, text) or re.search(title_rev, text):
                err(f"{path.relative_to(ROOT)}: titles the author with a role this repo does not use")
        for match in SECRET_ASSIGN.finditer(text):
            value = match.group(2).strip().strip("\"'")
            if value.lower() in {"", "null", "none", "~", "not-in-git", "<set-on-the-device>"}:
                continue
            err(f"{path.relative_to(ROOT)}: looks like a secret assignment ({match.group(1)})")
        if path.suffix.lower() in {".md", ".html", ".yaml", ".yml", ".kql", ".svg"}:
            for found in IPV4.findall(text):
                token = found.split("/")[0]
                try:
                    ip = ipaddress.ip_address(token)
                except ValueError:
                    continue
                if not in_docs_space(ip):
                    err(f"{path.relative_to(ROOT)}: address {found} is outside RFC 1918, RFC 5737, and the lab resolvers")


def check_vlan_octets(plan: dict) -> None:
    site_prefix = {"tor": "10.20", "dc-tor": "10.30", "hq": "10.10"}
    for row in plan.get("subnets") or []:
        vlan = row.get("vlan")
        site = row.get("site")
        if vlan is None or site not in site_prefix:
            continue
        expected = f"{site_prefix[site]}.{vlan}.0/24"
        if row.get("cidr") != expected:
            err(f"{site} VLAN {vlan} is {row.get('cidr')}, expected {expected}")
    dc01 = next((host for host in plan.get("hosts") or [] if host.get("name") == "dc01"), None)
    if dc01 is None or dc01.get("addresses") != ["10.20.20.10"]:
        err("dc01 must be exactly 10.20.20.10 on the TOR warehouse site")
    elif dc01.get("site") != "tor":
        err("dc01 must be on site tor")
    for host in plan.get("hosts") or []:
        if host.get("name") == "dc-wh1":
            err("dc-wh1 is not a name in this design; the warehouse DC is dc01")
        if "10.30.20.10" in (host.get("addresses") or []):
            err(f"{host.get('name')} uses 10.30.20.10; that address is not dc01 and is not assigned")


def check_readme() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    lines = [line for line in readme.splitlines()]
    first = lines[0] if lines else ""
    if first != "Lab design, not production.":
        err(f"README first line is {first!r}")
    if lines[-1] != "Documentation was drafted with AI-assisted tooling and is validated in my lab.":
        err("README must end with the authorship sentence")
    if "## Authorship" not in readme:
        err("README is missing the Authorship section")


def main() -> int:
    plan = load_yaml(ROOT / "catalog" / "ip-plan.yaml")
    assets = load_yaml(ROOT / "catalog" / "assets.yaml")
    risks = load_yaml(ROOT / "catalog" / "risk-register.yaml")
    bom = load_yaml(ROOT / "catalog" / "bom.yaml")
    policy = load_yaml(ROOT / "catalog" / "firewall-policy.yaml")
    check_ip_plan(plan)
    check_vlan_octets(plan)
    check_assets(assets, risks)
    check_risks(risks)
    check_bom(bom)
    check_firewall(policy)
    check_mentions(plan, assets, risks, bom, policy)
    check_json_files()
    check_dashboard()
    check_prose()
    check_readme()
    if ERRORS:
        print(f"{len(ERRORS)} validation error(s):", file=sys.stderr)
        for item in ERRORS:
            print(f"- {item}", file=sys.stderr)
        return 1
    print(
        "validated catalogs, workbook, dashboard export, sample dashboard, "
        "addresses, and documentation constraints"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
