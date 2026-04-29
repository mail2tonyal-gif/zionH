"""
Generates a PowerPoint DCS report from parsed FANUC DCS data.
"""

from pathlib import Path
from datetime import datetime

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN


# FANUC brand colors
FANUC_YELLOW = RGBColor(0xFF, 0xCC, 0x00)
FANUC_DARK   = RGBColor(0x1A, 0x1A, 0x2E)
WHITE        = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY   = RGBColor(0xF2, 0xF2, 0xF2)
MID_GRAY     = RGBColor(0xCC, 0xCC, 0xCC)
RED_ALERT    = RGBColor(0xC0, 0x39, 0x2B)
GREEN_OK     = RGBColor(0x27, 0xAE, 0x60)


def _set_cell_bg(cell, color: RGBColor):
    from pptx.oxml.ns import qn
    from lxml import etree
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    solidFill = etree.SubElement(tcPr, qn("a:solidFill"))
    srgbClr = etree.SubElement(solidFill, qn("a:srgbClr"))
    srgbClr.set("val", f"{color[0]:02X}{color[1]:02X}{color[2]:02X}")


def _add_slide(prs: Presentation, layout_index: int = 6):
    layout = prs.slide_layouts[layout_index]
    return prs.slides.add_slide(layout)


def _add_title_box(slide, title: str, subtitle: str = ""):
    txBox = slide.shapes.add_textbox(Inches(0), Inches(0), Inches(10), Inches(1.4))
    tf = txBox.text_frame
    tf.word_wrap = False

    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    run = p.add_run()
    run.text = title
    run.font.bold = True
    run.font.size = Pt(28)
    run.font.color.rgb = FANUC_DARK

    if subtitle:
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.LEFT
        r2 = p2.add_run()
        r2.text = subtitle
        r2.font.size = Pt(13)
        r2.font.color.rgb = RGBColor(0x55, 0x55, 0x55)


def _add_accent_bar(slide):
    bar = slide.shapes.add_shape(
        1,  # MSO_SHAPE_TYPE.RECTANGLE
        Inches(0), Inches(1.35),
        Inches(10), Inches(0.06),
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = FANUC_YELLOW
    bar.line.fill.background()


def _add_table(slide, headers: list, rows: list, top: float, col_widths: list = None):
    cols = len(headers)
    col_widths = col_widths or [Inches(10 / cols)] * cols
    table_width = sum(col_widths)
    left = Inches(0.3)
    height = Inches(0.4 * (len(rows) + 1))

    tbl = slide.shapes.add_table(len(rows) + 1, cols, left, Inches(top), table_width, height).table

    for c, header in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.text = header
        _set_cell_bg(cell, FANUC_DARK)
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.runs[0] if p.runs else p.add_run()
        run.font.bold = True
        run.font.size = Pt(11)
        run.font.color.rgb = WHITE

    for r, row in enumerate(rows):
        bg = LIGHT_GRAY if r % 2 == 0 else WHITE
        for c, val in enumerate(row):
            cell = tbl.cell(r + 1, c)
            cell.text = str(val)
            _set_cell_bg(cell, bg)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            run = p.runs[0] if p.runs else p.add_run()
            run.font.size = Pt(10)
            run.font.color.rgb = FANUC_DARK

    for c, w in enumerate(col_widths):
        for r in range(len(rows) + 1):
            tbl.cell(r, c).width = w

    return tbl


def _slide_cover(prs: Presentation, report_data: dict):
    slide = _add_slide(prs, 6)

    bg = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(10), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = FANUC_DARK
    bg.line.fill.background()

    accent = slide.shapes.add_shape(1, Inches(0), Inches(5.2), Inches(10), Inches(0.12))
    accent.fill.solid()
    accent.fill.fore_color.rgb = FANUC_YELLOW
    accent.line.fill.background()

    title_box = slide.shapes.add_textbox(Inches(0.6), Inches(1.8), Inches(8.8), Inches(2))
    tf = title_box.text_frame

    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = "ROBO G"
    r.font.size = Pt(52)
    r.font.bold = True
    r.font.color.rgb = FANUC_YELLOW

    p2 = tf.add_paragraph()
    r2 = p2.add_run()
    r2.text = "DCS Configuration Report"
    r2.font.size = Pt(26)
    r2.font.bold = False
    r2.font.color.rgb = WHITE

    ver = report_data.get("verification") or {}
    sys_info = ver.get("raw_sections", {}).get("SYSTEM INFO", [])
    robot = next((l.split("=")[1].strip() for l in sys_info if "Robot Model" in l), "FANUC Robot")
    ctrl  = next((l.split("=")[1].strip() for l in sys_info if "Controller" in l), "R-30iB")

    sub_box = slide.shapes.add_textbox(Inches(0.6), Inches(4.0), Inches(8.8), Inches(1))
    tf2 = sub_box.text_frame
    p3 = tf2.paragraphs[0]
    r3 = p3.add_run()
    r3.text = f"Robot: {robot}   |   Controller: {ctrl}"
    r3.font.size = Pt(14)
    r3.font.color.rgb = MID_GRAY

    date_box = slide.shapes.add_textbox(Inches(0.6), Inches(5.5), Inches(8.8), Inches(0.5))
    tf3 = date_box.text_frame
    p4 = tf3.paragraphs[0]
    r4 = p4.add_run()
    r4.text = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    r4.font.size = Pt(11)
    r4.font.color.rgb = MID_GRAY


def _slide_system_info(prs: Presentation, report_data: dict):
    slide = _add_slide(prs, 6)
    _add_accent_bar(slide)
    _add_title_box(slide, "System Information", "Robot and controller details")

    ver = report_data.get("verification") or {}
    sys_info = ver.get("raw_sections", {}).get("SYSTEM INFO", [])

    rows = []
    for line in sys_info:
        if "=" in line:
            k, v = line.split("=", 1)
            rows.append([k.strip(), v.strip()])

    if rows:
        _add_table(
            slide, ["Parameter", "Value"], rows, top=1.7,
            col_widths=[Inches(4), Inches(5.5)]
        )


def _slide_zones_summary(prs: Presentation, report_data: dict):
    slide = _add_slide(prs, 6)
    _add_accent_bar(slide)
    _add_title_box(slide, "DCS Zone Summary", "All configured safety zones")

    pos_checks = report_data.get("position_checks", [])
    ver = report_data.get("verification") or {}
    zones_from_vrfy = ver.get("zones", []) if ver else []

    rows = []
    for z in pos_checks:
        name = z.get("parameters", {}).get("Zone Name", f"Zone {z.get('zone_number','?')}")
        check_type = z.get("parameters", {}).get("Check Type", "CART")
        stop_type  = z.get("parameters", {}).get("Stop Type", "—")
        enable     = z.get("parameters", {}).get("Enable", "—")
        comment    = z.get("parameters", {}).get("Comment", "")
        rows.append([name, check_type, stop_type, enable, comment])

    if not rows:
        for z in zones_from_vrfy:
            name  = z.get("Zone Name", z.get("section", "Unknown"))
            ztype = z.get("_type", "CART CHECK")
            stop  = z.get("Stop Type", "—")
            ena   = z.get("Enable", "—")
            comment = z.get("Comment", "")
            rows.append([name, ztype, stop, ena, comment])

    if rows:
        _add_table(
            slide,
            ["Zone Name", "Type", "Stop Type", "Enabled", "Comment"],
            rows, top=1.7,
            col_widths=[Inches(2.0), Inches(1.4), Inches(1.2), Inches(1.0), Inches(3.9)]
        )


def _slide_zone_detail(prs: Presentation, zone: dict, zone_index: int):
    slide = _add_slide(prs, 6)
    _add_accent_bar(slide)

    params = zone.get("parameters", {})
    name = params.get("Zone Name", f"Zone {zone.get('zone_number', zone_index + 1)}")
    check_type = params.get("Check Type", "CARTESIAN")

    _add_title_box(slide, f"Zone Detail: {name}", f"Type: {check_type}")

    rows = [[k, v] for k, v in params.items() if k not in ("Zone Name", "Check Type", "Comment")]
    if rows:
        _add_table(
            slide, ["Parameter", "Value"], rows, top=1.7,
            col_widths=[Inches(3.5), Inches(6.0)]
        )


def _slide_speed_checks(prs: Presentation, report_data: dict):
    ver = report_data.get("verification") or {}
    speed_checks = ver.get("speed_checks", []) if ver else []

    if not speed_checks:
        return

    slide = _add_slide(prs, 6)
    _add_accent_bar(slide)
    _add_title_box(slide, "Speed Check Configuration", "DCS speed monitoring zones")

    rows = []
    for sc in speed_checks:
        name  = sc.get("Zone Name", sc.get("section", "Speed Check"))
        limit = sc.get("Speed Limit", "—")
        units = sc.get("Units", "mm/s")
        trig  = sc.get("Trigger", "—")
        ena   = sc.get("Enable", "—")
        comment = sc.get("Comment", "")
        rows.append([name, f"{limit} {units}", trig, ena, comment])

    _add_table(
        slide,
        ["Zone Name", "Speed Limit", "Trigger Signal", "Enabled", "Comment"],
        rows, top=1.7,
        col_widths=[Inches(2.0), Inches(1.5), Inches(1.5), Inches(1.0), Inches(3.5)]
    )


def _slide_io_assignments(prs: Presentation, report_data: dict):
    io_data = report_data.get("io_assignments", [])
    if not io_data:
        return

    slide = _add_slide(prs, 6)
    _add_accent_bar(slide)
    _add_title_box(slide, "Safe I/O Assignments", "DCSIOC.SV — signal routing configuration")

    rows = []
    for assignment in io_data:
        signals = assignment.get("signals", {})
        name    = signals.get("Signal Name", assignment.get("raw_header", "—"))
        in_type = signals.get("Input Type", "—")
        in_num  = signals.get("Input Number", "—")
        out_type = signals.get("Output Type", "—")
        out_num = signals.get("Output Number", "—")
        logic   = signals.get("Logic", "—")
        comment = signals.get("Comment", "")
        rows.append([name, f"{in_type}[{in_num}]", f"{out_type}[{out_num}]", logic, comment])

    _add_table(
        slide,
        ["Signal Name", "Input", "Output", "Logic", "Comment"],
        rows, top=1.7,
        col_widths=[Inches(2.0), Inches(1.5), Inches(1.5), Inches(1.0), Inches(3.5)]
    )


def generate_pptx(report_data: dict, output_path: str) -> str:
    """Generate a DCS PowerPoint report from parsed data. Returns the output path."""
    prs = Presentation()
    prs.slide_width  = Inches(10)
    prs.slide_height = Inches(7.5)

    _slide_cover(prs, report_data)
    _slide_system_info(prs, report_data)
    _slide_zones_summary(prs, report_data)

    for i, zone in enumerate(report_data.get("position_checks", [])):
        _slide_zone_detail(prs, zone, i)

    _slide_speed_checks(prs, report_data)
    _slide_io_assignments(prs, report_data)

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    return str(out)
