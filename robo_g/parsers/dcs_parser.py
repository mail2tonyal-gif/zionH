"""
Parses FANUC DCS files: DCSVRFY.DG, DCSPOS.SV, DCSIOC.SV
Extracts zones, speed checks, and I/O assignments into structured dicts.
"""

import re
from pathlib import Path


def parse_dcsvrfy(filepath: str) -> dict:
    """Parse DCSVRFY.DG verification file into structured data."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {filepath}")

    data = {
        "source_file": path.name,
        "zones": [],
        "speed_checks": [],
        "io_assignments": [],
        "raw_sections": {},
    }

    current_section = None
    current_block = {}

    with open(path, "r", errors="replace") as f:
        lines = f.readlines()

    for line in lines:
        line = line.rstrip()

        # Detect section headers
        if re.match(r"^\[.*\]$", line):
            if current_block and current_section:
                _store_block(data, current_section, current_block)
            current_section = line.strip("[]").strip()
            current_block = {}
            if current_section not in data["raw_sections"]:
                data["raw_sections"][current_section] = []
            continue

        # Store raw section lines
        if current_section:
            data["raw_sections"].setdefault(current_section, []).append(line)

        # Parse key=value pairs
        kv = re.match(r"^\s*(.+?)\s*=\s*(.+)$", line)
        if kv and current_section:
            current_block[kv.group(1).strip()] = kv.group(2).strip()

        # Detect zone blocks by common DCS keywords
        if re.search(r"(CART|JOINT|SPEED)\s+CHECK", line, re.IGNORECASE):
            current_block["_type"] = re.search(
                r"(CART|JOINT|SPEED)\s+CHECK", line, re.IGNORECASE
            ).group(0).upper()

    # Store last block
    if current_block and current_section:
        _store_block(data, current_section, current_block)

    return data


def _store_block(data: dict, section: str, block: dict):
    block_type = block.get("_type", "").upper()
    if "SPEED" in block_type:
        data["speed_checks"].append({**block, "section": section})
    elif "CART" in block_type or "JOINT" in block_type:
        data["zones"].append({**block, "section": section})
    else:
        # Generic I/O or config block
        if any(k.lower().startswith("io") or "signal" in k.lower() for k in block):
            data["io_assignments"].append({**block, "section": section})


def parse_dcspos(filepath: str) -> list[dict]:
    """Parse DCSPOS.SV for position/speed check parameters."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {filepath}")

    zones = []
    current_zone = None

    with open(path, "r", errors="replace") as f:
        for line in f:
            line = line.rstrip()

            # Zone header pattern: e.g. "Zone[1]:" or "/ZONE 1"
            zone_header = re.match(r".*[Zz]one\s*[\[\(]?(\d+)[\]\)]?\s*[:/]?", line)
            if zone_header:
                if current_zone:
                    zones.append(current_zone)
                current_zone = {"zone_number": int(zone_header.group(1)), "parameters": {}}
                continue

            kv = re.match(r"^\s*(.+?)\s*=\s*(.+)$", line)
            if kv and current_zone is not None:
                current_zone["parameters"][kv.group(1).strip()] = kv.group(2).strip()

    if current_zone:
        zones.append(current_zone)

    return zones


def parse_dcsioc(filepath: str) -> list[dict]:
    """Parse DCSIOC.SV for safe I/O connect assignments."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {filepath}")

    assignments = []
    current = {}

    with open(path, "r", errors="replace") as f:
        for line in f:
            line = line.rstrip()

            # New assignment block
            if re.match(r"^\s*\*", line) or re.match(r"^/", line):
                if current:
                    assignments.append(current)
                current = {"raw_header": line.strip(), "signals": {}}
                continue

            kv = re.match(r"^\s*(.+?)\s*=\s*(.+)$", line)
            if kv and current:
                current["signals"][kv.group(1).strip()] = kv.group(2).strip()

    if current:
        assignments.append(current)

    return assignments


def load_all(dcsvrfy_path: str = None, dcspos_path: str = None, dcsioc_path: str = None) -> dict:
    """Load and merge all available DCS files into one report-ready dict."""
    report = {
        "verification": None,
        "position_checks": [],
        "io_assignments": [],
    }

    if dcsvrfy_path:
        report["verification"] = parse_dcsvrfy(dcsvrfy_path)

    if dcspos_path:
        report["position_checks"] = parse_dcspos(dcspos_path)

    if dcsioc_path:
        report["io_assignments"] = parse_dcsioc(dcsioc_path)

    return report
