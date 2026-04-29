"""
Robo G — DCS Report Generator
Usage:
    python -m robo_g.main --dcsvrfy DCSVRFY.DG --dcspos DCSPOS.SV --dcsioc DCSIOC.SV --output report.pptx
"""

import argparse
import sys
from pathlib import Path

from robo_g.parsers.dcs_parser import load_all
from robo_g.generators.pptx_generator import generate_pptx


def main():
    parser = argparse.ArgumentParser(
        prog="robo_g",
        description="Robo G: Generate a PowerPoint DCS report from FANUC Roboguide files",
    )
    parser.add_argument("--dcsvrfy", metavar="FILE", help="Path to DCSVRFY.DG")
    parser.add_argument("--dcspos",  metavar="FILE", help="Path to DCSPOS.SV")
    parser.add_argument("--dcsioc",  metavar="FILE", help="Path to DCSIOC.SV")
    parser.add_argument(
        "--output", metavar="FILE", default="DCS_Report.pptx",
        help="Output PowerPoint file path (default: DCS_Report.pptx)"
    )
    args = parser.parse_args()

    if not any([args.dcsvrfy, args.dcspos, args.dcsioc]):
        parser.print_help()
        print("\nError: provide at least one DCS input file.")
        sys.exit(1)

    print("Robo G — DCS Report Generator")
    print("=" * 40)

    print("Parsing DCS files...")
    report_data = load_all(
        dcsvrfy_path=args.dcsvrfy,
        dcspos_path=args.dcspos,
        dcsioc_path=args.dcsioc,
    )

    zones = len(report_data.get("position_checks", []))
    io    = len(report_data.get("io_assignments", []))
    ver   = report_data.get("verification") or {}
    speed = len(ver.get("speed_checks", []))

    print(f"  Zones found       : {zones}")
    print(f"  Speed checks found: {speed}")
    print(f"  I/O assignments   : {io}")

    print(f"\nGenerating PowerPoint: {args.output}")
    out = generate_pptx(report_data, args.output)
    print(f"Done! Report saved to: {out}")


if __name__ == "__main__":
    main()
