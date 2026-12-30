#!/usr/bin/env python3
"""Build the flagship 25-slide deep-dive presentation for the 2026 RSI Academic Survey.

Outputs:
  slides/14_RSI_Academic_Survey_2026_DeepDive.pptx

Design principles:
  - 16:9 widescreen (13.333 in x 7.5 in)
  - Executive Academic-Systems visual hierarchy (Deep Navy / Deep Teal / Slate / Emerald / Amber / Purple)
  - Zero-distortion aspect-ratio image fitting for all synthesis charts and verified original arXiv figures
  - Synchronized 100% with the 2026-12-30 full survey edition:
    Ch. 0-14 + Appendices A & B | 21.6 万字符 | 23 HD Figures (14 Synthesis + 9 arXiv Originals) |
    25 Tables | 142 Verified Clickable References (142/142 Standalone Main-Body Prose Citations) | 22 轮思辨纪要
"""

from __future__ import annotations

import pathlib
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "survey" / "figures"
ORIG_DIR = FIG_DIR / "originals"
OUT_PPTX = ROOT / "slides" / "14_RSI_Academic_Survey_2026_DeepDive.pptx"

FONT_MAIN = "Noto Sans CJK SC"
FONT_MONO = "Noto Sans Mono CJK SC"
TOTAL_PAGES = 25

# Palette
C_DARK_BG   = RGBColor(0x0F, 0x17, 0x2A)  # Slate 900
C_NAVY      = RGBColor(0x1E, 0x27, 0x61)  # Deep Navy
C_TEAL      = RGBColor(0x0F, 0x5B, 0x78)  # Deep Teal
C_CYAN      = RGBColor(0x0E, 0xA5, 0xE9)  # Accent Sky
C_GREEN     = RGBColor(0x13, 0x73, 0x33)  # Verified Evidence Green
C_AMBER     = RGBColor(0xB0, 0x60, 0x00)  # Bottleneck Amber
C_RED       = RGBColor(0xB9, 0x1C, 0x1C)  # Risk / Alert Red
C_PURPLE    = RGBColor(0x6D, 0x28, 0xD9)  # Meta-Evolution Purple
C_CANVAS    = RGBColor(0xF8, 0xFA, 0xFC)  # Clean Light Canvas
C_WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
C_TEXT      = RGBColor(0x1E, 0x29, 0x3B)  # Slate 800
C_MUTED     = RGBColor(0x64, 0x74, 0x8B)  # Slate 500
C_BORDER    = RGBColor(0xCB, 0xD5, 0xE1)  # Slate 300
C_SOFT_BLUE = RGBColor(0xEF, 0xF6, 0xFF)
C_SOFT_TEAL = RGBColor(0xEC, 0xFE, 0xFF)
C_SOFT_GRN  = RGBColor(0xE6, 0xF4, 0xEA)
C_SOFT_AMB  = RGBColor(0xFF, 0xF8, 0xE1)
C_SOFT_PUR  = RGBColor(0xF5, 0xF3, 0xFF)
C_SOFT_RED  = RGBColor(0xFE, 0xF2, 0xF2)
C_ROW_ALT   = RGBColor(0xF1, 0xF5, 0xF9)

SLIDE_W = 13.333
SLIDE_H = 7.5


def new_prs() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    return prs


def add_blank(prs: Presentation, bg_color: RGBColor = C_CANVAS):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = bg_color
    return slide


def set_notes(slide, text: str) -> None:
    ns = slide.notes_slide
    tf = ns.notes_text_frame
    tf.clear()
    tf.text = text.strip()


def add_rect(
    slide, x: float, y: float, w: float, h: float,
    fill: RGBColor | None = C_WHITE,
    border: RGBColor | None = C_BORDER,
    border_pt: float = 0.75,
    rounded: bool = False,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.04
    if fill is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    else:
        shp.fill.background()
    if border is not None:
        shp.line.color.rgb = border
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_text_box(
    slide, x: float, y: float, w: float, h: float,
    text: str = "", size: float = 11.5, bold: bool = False,
    color: RGBColor = C_TEXT, align=PP_ALIGN.LEFT,
    font: str = FONT_MAIN, valign=MSO_ANCHOR.TOP,
    line_spacing: float = 1.15,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = text
        r.font.name = font
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def add_rich_bullets(
    slide, x: float, y: float, w: float, h: float,
    items: list[tuple[str, str, RGBColor]],
    font_size: float = 10.8,
    body_color: RGBColor = C_TEXT,
    space_after: float = 4.5,
    line_spacing: float = 1.15,
    bullet_char: str = "▸ ",
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, (lead, body, col) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        if bullet_char:
            rb = p.add_run()
            rb.text = bullet_char
            rb.font.name = FONT_MAIN
            rb.font.size = Pt(font_size)
            rb.font.bold = True
            rb.font.color.rgb = col
        if lead:
            rl = p.add_run()
            rl.text = lead
            rl.font.name = FONT_MAIN
            rl.font.size = Pt(font_size)
            rl.font.bold = True
            rl.font.color.rgb = col
        if body:
            rt = p.add_run()
            rt.text = body
            rt.font.name = FONT_MAIN
            rt.font.size = Pt(font_size)
            rt.font.bold = False
            rt.font.color.rgb = body_color
    return tb


def add_header(slide, section_tag: str, title: str, subtitle: str, page_num: int, total_pages: int = TOTAL_PAGES):
    # Top accent strip
    add_rect(slide, 0, 0, SLIDE_W, 0.08, fill=C_NAVY, border=None)
    add_rect(slide, 0, 0, 3.1, 0.08, fill=C_CYAN, border=None)
    # Section pill
    pill = add_rect(slide, 0.45, 0.19, 2.38, 0.27, fill=C_NAVY, border=None, rounded=True)
    tf = pill.text_frame
    tf.margin_left = Inches(0.06)
    tf.margin_top = Inches(0.02)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = section_tag
    r.font.name = FONT_MAIN
    r.font.size = Pt(8.5)
    r.font.bold = True
    r.font.color.rgb = C_WHITE
    # Title & subtitle (adaptive font size prevents wrapping onto subtitle)
    eff_len = sum(1.0 if ord(ch) > 127 else 0.55 for ch in title)
    title_pt = 18.0 if eff_len <= 28 else (16.4 if eff_len <= 33 else 15.0)
    add_text_box(slide, 2.94, 0.14, 9.94, 0.38, title, size=title_pt, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE)
    add_text_box(slide, 0.45, 0.54, 12.43, 0.28, subtitle, size=10.0, bold=False, color=C_MUTED)
    # Thin divider
    add_rect(slide, 0.45, 0.85, 12.43, 0.015, fill=C_BORDER, border=None)
    # Footer
    add_rect(slide, 0.45, 7.12, 12.43, 0.012, fill=C_BORDER, border=None)
    add_text_box(
        slide, 0.45, 7.15, 9.8, 0.26,
        "递归自我改进（RSI）学术综述与异构计算体系结构研究（2026 完整版 · 142 篇一手文献） · github.com/backyes/rsi-survey",
        size=8.1, color=C_MUTED,
    )
    add_text_box(
        slide, 11.4, 7.15, 1.48, 0.26,
        f"{page_num:02d} / {total_pages:02d}",
        size=8.6, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT,
    )


def add_card(
    slide, x: float, y: float, w: float, h: float,
    title: str, accent: RGBColor = C_NAVY, bg: RGBColor = C_WHITE,
    title_size: float = 11.0,
):
    add_rect(slide, x, y, w, h, fill=bg, border=C_BORDER, border_pt=0.75, rounded=True)
    add_rect(slide, x, y, w, 0.30, fill=accent, border=None, rounded=False)
    add_text_box(
        slide, x + 0.08, y + 0.02, w - 0.16, 0.26,
        title, size=title_size, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE,
    )


def add_picture_fit(
    slide, img_path: pathlib.Path,
    x: float, y: float, max_w: float, max_h: float,
    caption: str = "", card_bg: RGBColor = C_WHITE, border: RGBColor = C_BORDER,
):
    add_rect(slide, x, y, max_w, max_h, fill=card_bg, border=border, border_pt=0.75, rounded=True)
    cap_h = 0.27 if caption else 0.0
    pad = 0.07
    avail_w = max_w - 2 * pad
    avail_h = max_h - 2 * pad - cap_h
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(avail_w / iw, avail_h / ih)
    pw, ph = iw * ratio, ih * ratio
    px = x + pad + (avail_w - pw) / 2.0
    py = y + pad + (avail_h - ph) / 2.0
    slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), width=Inches(pw), height=Inches(ph))
    if caption:
        add_text_box(
            slide, x + 0.06, y + max_h - cap_h - 0.02, max_w - 0.12, cap_h,
            caption, size=7.8, bold=False, color=C_MUTED, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
        )


def _set_cell_border(cell, color_hex="CBD5E1", width_emu="6350"):
    tcPr = cell._tc.get_or_add_tcPr()
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        ln = OxmlElement(f"a:{edge}")
        ln.set("w", width_emu)
        ln.set("cap", "flat")
        ln.set("cmpd", "sng")
        ln.set("algn", "ctr")
        solidFill = OxmlElement("a:solidFill")
        srgbClr = OxmlElement("a:srgbClr")
        srgbClr.set("val", color_hex)
        solidFill.append(srgbClr)
        ln.append(solidFill)
        tcPr.append(ln)


def add_table(
    slide, x: float, y: float, w: float, h: float,
    rows: list[list[str]], col_widths: list[float],
    font_size: float = 9.0, header_bg: RGBColor = C_NAVY,
):
    n_rows, n_cols = len(rows), len(rows[0])
    tbl_shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    total_cw = sum(col_widths)
    for c_idx, cw in enumerate(col_widths):
        tbl.columns[c_idx].width = Inches(w * cw / total_cw)
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            cell.fill.solid()
            if r_idx == 0:
                cell.fill.fore_color.rgb = header_bg
            else:
                cell.fill.fore_color.rgb = C_WHITE if r_idx % 2 == 1 else C_ROW_ALT
            _set_cell_border(cell)
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.line_spacing = 1.07
            r = p.add_run()
            r.text = val
            r.font.name = FONT_MAIN
            r.font.size = Pt(font_size if r_idx > 0 else font_size + 0.3)
            r.font.bold = (r_idx == 0 or c_idx == 0)
            r.font.color.rgb = C_WHITE if r_idx == 0 else (C_NAVY if c_idx == 0 else C_TEXT)
    return tbl_shape


def add_kpi_strip(slide, x: float, y: float, w: float, h: float, kpis: list[tuple[str, str, RGBColor]]):
    gap = 0.14
    n = len(kpis)
    cw = (w - gap * (n - 1)) / n
    for i, (num, label, col) in enumerate(kpis):
        cx = x + i * (cw + gap)
        add_rect(slide, cx, y, cw, h, fill=C_WHITE, border=C_BORDER, border_pt=0.75, rounded=True)
        add_rect(slide, cx, y, 0.08, h, fill=col, border=None)
        add_text_box(slide, cx + 0.13, y + 0.04, cw - 0.17, 0.34, num, size=14.8, bold=True, color=col)
        add_text_box(slide, cx + 0.13, y + 0.38, cw - 0.17, h - 0.40, label, size=8.4, color=C_TEXT, line_spacing=1.08)


# ==============================================================================
# SLIDE BUILDERS (25 DEEP-DIVE TECHNICAL SLIDES)
# ==============================================================================

def build_deck():
    prs = new_prs()

    # ------------------------------------------------------------------
    # SLIDE 1: COVER (Dark Navy Executive Academic Keynote)
    # ------------------------------------------------------------------
    s = add_blank(prs, C_DARK_BG)
    add_rect(s, 0, 0, 0.22, SLIDE_H, fill=C_CYAN, border=None)
    add_rect(s, 0.22, 0, 0.08, SLIDE_H, fill=C_TEAL, border=None)
    add_rect(s, 0.85, 0.98, 4.35, 0.34, fill=C_TEAL, border=None, rounded=True)
    add_text_box(s, 0.92, 1.00, 4.20, 0.30, "ACADEMIC SURVEY & SYSTEMS DEEP DIVE · FULL EDITION 2026", size=9.2, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE)

    add_text_box(
        s, 0.85, 1.54, 11.7, 1.38,
        "递归自我改进（RSI）学术综述与\n异构计算体系结构深度研究",
        size=34, bold=True, color=C_WHITE, line_spacing=1.18,
    )
    add_text_box(
        s, 0.85, 3.08, 11.6, 0.82,
        "Recursive Self-Improvement in AI Systems: Production Specimens, CommEvolve Collective Optimization,\nGlobal Big-Tech Practices, Huawei Ascend CANNBot-RSI & Meta PyTorch KernelAgent Source Anatomy",
        size=13.0, bold=False, color=RGBColor(0x94, 0xA3, 0xB8), line_spacing=1.25,
    )
    add_rect(s, 0.85, 4.10, 11.6, 0.025, fill=C_CYAN, border=None)

    metrics = [
        ("21.6 万字符 / 14 主章", "开篇第 0 章 + 14 大主章 + 双附录\n覆盖 2023–2026 年 1,200+ 前沿研究"),
        ("23 张高清图（9 原图）", "14 张综合体系图 + 9 张 arXiv 原图\n含模型融合、CommEvolve 与 KernelAgent"),
        ("142 篇全正文独立引用", "142/142 零漏引 · 37/37 arXiv 映射\n顶会 + 财报 S-1 + 源码/硬件实测"),
        ("三生态源码 + 原型验证", "欧美巨头 × 昇腾 CANNBot × KernelAgent\n4.9 原型 5/5 单测 + 4.11 通信设计"),
    ]
    mw = 2.75
    mgap = 0.20
    for i, (m_top, m_sub) in enumerate(metrics):
        mx = 0.85 + i * (mw + mgap)
        add_rect(s, mx, 4.42, mw, 1.54, fill=RGBColor(0x1E, 0x29, 0x3B), border=C_TEAL, border_pt=1.0, rounded=True)
        add_text_box(s, mx + 0.14, 4.56, mw - 0.28, 0.42, m_top, size=13.6, bold=True, color=C_CYAN)
        add_text_box(s, mx + 0.14, 5.02, mw - 0.28, 0.86, m_sub, size=9.4, color=RGBColor(0xE2, 0xE8, 0xF0), line_spacing=1.22)

    add_text_box(
        s, 0.85, 6.42, 11.6, 0.55,
        "报告编号：14_RSI_Academic_Survey_2026   •   开源仓库：github.com/backyes/rsi-survey   •   2026 年 12 月 30 日（25 页完整更新版）",
        size=10.3, color=RGBColor(0x94, 0xA3, 0xB8),
    )
    set_notes(s, "开场说明：本 25 页完整版汇报与 21.6 万字学术综述（25 表、23 图、142 篇全正文独立引用、22 轮研究思辨）实时同步，全篇重点论文均按“设计权衡 × 一手教训 × 坦承局限”深剖，并完整涵盖第 4.11 节 CommEvolve 通信库扩展与第 9 章 Meta PyTorch 开源 KernelAgent 源码解剖及与 KernelEvolve 七维对照。")

    # ------------------------------------------------------------------
    # SLIDE 2: EXECUTIVE SUMMARY (3-Layer Paradigm Gap + 6-Stage Roadmap)
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "EXECUTIVE SUMMARY", "全篇核心结论总览：三层演进代差、三生态源码与四层底座重构", "浓缩全篇 14 大主章、16 项核心论断与 22 轮深度思辨的系统学判断——直击负载本质、模型参数双速融合、通信库演化与同门源码对比", 2)

    cols = [
        (
            "代差一：RSI vs. Agent+GitHub+文档+记忆",
            C_NAVY, C_SOFT_BLUE,
            [
                ("软件编排 vs. 递归闭环：", "前者仍由人类主导循环（即便 Anthropic S-1 披露 AI 写 >90% 代码、OpenAI Codex 科研决策月增 16×，仍存 51% 静默改动盲区 [75, 77]）；RSI 将多岛谱系、刚性漏斗与并发算力池框架化，在 L3–L5 阶跃上自主改写自身脚手架、验证器乃至权重 θ。"),
                ("Coding Agent 负载特征：", "强交互、突发稀疏、高前缀 KV 复用、轻量单测沙箱（TraceLab [36] 推理解耦流）。"),
                ("RSI 四池强耦合负载：", "Rollout + 真机/消毒验证 + 梯度更新 + 谱系控制面，长尾与压测占 70%–90%+ 墙钟。"),
            ],
        ),
        (
            "代差二：RSI vs. 传统 RL 后训练框架",
            C_TEAL, C_SOFT_TEAL,
            [
                ("同源骨架下的内核质变：", "传统 RLHF/静态 RLVR 面向固定题库、单层权重微调、静态轻量 RM 与短周期收敛；RSI 面对内生课程、五元组递归继承与对抗评估共演化 [10, 62]。"),
                ("四大一级系统瓶颈引爆：", "（1）TB 级权重跨池热重排与静态 NCCL 容错失效 [16, 58, 59]；（2）训推数值不一致（TIM）诱发长周期 MoE 崩塌 [49–51]；（3）长尾阻塞致纯加推理卡仅获 1.2–1.3× [22]；（4）防 78.26% 过峰退化 [103] 的每步零开销快照 [28]。"),
            ],
        ),
        (
            "代差三：超节点“双异构”× 通算前置减载",
            C_PURPLE, C_SOFT_PUR,
            [
                ("计算芯片异构双重驱动：", "四池负载分化 + RSI 自主吸收硬件手册合成算子（KernelEvolve [40] 跨 GPU/MTIA），正反馈加速“训推双栖芯片 + 解码/DSA 核 + 高带宽 CPU + DPU”域内融合。"),
                ("存储介质异构四数量级分层：", "倒逼 SRAM/HBM ↔ 一致池化 DRAM/CXL ↔ 高 IOPS SCM/NVMe 统一编址多层栈 [52, 57]。"),
                ("通算前置过滤成 TCO 首要杠杆：", "AWS Graviton CPU 财报铁证 [84] 与华为 CANNBot-RSI 零 NPU 锁纯 CPU 漏斗 [92] 殊途同归。"),
            ],
        ),
    ]
    cw = 3.98
    cgap = 0.24
    for i, (ctitle, ccol, cbg, citems) in enumerate(cols):
        cx = 0.45 + i * (cw + cgap)
        add_card(s, cx, 0.98, cw, 4.46, ctitle, accent=ccol, bg=cbg, title_size=10.6)
        add_rich_bullets(s, cx + 0.08, 1.35, cw - 0.16, 4.02, [(a, b, ccol) for a, b in citems], font_size=9.7, space_after=5.0, line_spacing=1.16)

    # Bottom 6-stage report roadmap strip
    add_rect(s, 0.45, 5.60, 12.43, 1.38, fill=C_WHITE, border=C_BORDER, rounded=True)
    add_text_box(s, 0.58, 5.67, 12.1, 0.25, "全篇六段式汇报路线图（工业标本权衡 → 双轴辨析 → 第一性原理与 CommEvolve → 8 篇头部深剖 → 巨头×昇腾×KernelAgent → 治理）", size=9.3, bold=True, color=C_NAVY)
    stages = [
        ("01 工业标本剖析", "Ch.0 KernelEvolve\n架构权衡/教训/不足", C_NAVY),
        ("02 三维本质辨析", "Ch.1–3, 4.10, 5–6\nAgent / RL / 参数融合", C_TEAL),
        ("03 第一性原理+通信", "Ch.4.1–4.11\n双异构、原型与 CommEvolve", C_GREEN),
        ("04 头部架构深剖", "Ch.7 (8 篇一手权衡)\nShinka/EvoX/Hyper 等", C_PURPLE),
        ("05 巨头×双开源源码", "Ch.8–10 巨头/CANNBot\n& KernelAgent vs. Evolve", C_RED),
        ("06 基准案例与治理", "Ch.11–14 & 附录 A/B\n5 重防线与 142 篇溯源", C_AMBER),
    ]
    sw = 1.92
    sgap = 0.13
    for i, (st, sd, sc) in enumerate(stages):
        sx = 0.58 + i * (sw + sgap)
        add_rect(s, sx, 5.98, sw, 0.88, fill=C_CANVAS, border=sc, border_pt=1.0, rounded=True)
        add_text_box(s, sx + 0.06, 6.02, sw - 0.12, 0.25, st, size=9.1, bold=True, color=sc)
        add_text_box(s, sx + 0.06, 6.28, sw - 0.12, 0.54, sd, size=8.2, color=C_TEXT, line_spacing=1.12)

    set_notes(s, "本页凝练全篇最核心的三大体系结构与产业判断，并把后续 23 页的叙事拆解为六大板块：开篇从 Meta KernelEvolve 真实权衡切入，第 4.11 节演进至分布式通信库 CommEvolve，第 6 章下潜模型参数层论证双速融合，第 7/12 章对 8 篇核心论文深剖，第 9–10 章直面华为 CANNBot-RSI 与 Meta KernelAgent 源码。")

    # ------------------------------------------------------------------
    # SLIDE 3: CH.0 META KERNELEVOLVE — TRADE-OFFS, LESSONS & LIMITATIONS
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.0 · 真实生产标本", "Meta KernelEvolve（ISCA 2026）：架构权衡、五大产线教训与六大不足", "拒绝教科书式罗列：直击“三维维度灾难”与 10–20 ms 部署阻塞，还原作者为何否决替代方案及真实落地边界 [40]", 3)

    add_picture_fit(
        s, ORIG_DIR / "orig_kernelevolve_arch.png",
        0.45, 0.96, 12.43, 3.16,
        caption="原图 0-A：Meta KernelEvolve 原始全栈架构——两阶段图/树搜索、Universal Operator、两阶段条件检索、五列关系表/对象存储与 FaaS 解释器（ISCA 2026, arXiv:2512.23236, Fig. 1 [40]）",
    )

    # Bottom-left: Why Tree Search + Universal Operator (rejected alternatives!)
    add_card(s, 0.45, 4.24, 6.12, 2.78, "一、四大架构权衡：作者为什么否决其他路线？[40]", accent=C_NAVY, bg=C_WHITE, title_size=10.1)
    add_rich_bullets(
        s, 0.53, 4.59, 5.96, 2.38,
        [
            ("为何选图/树搜索（否决 One-Shot / 线性迭代 / 纯 RL）：", "纯 RL（AutoTriton/Kevin）难以适配零语料自研芯片 MTIA 与 200+ 长尾算子；两阶段图搜索（0–10 步无记忆 Draft → 10–50 步祖先反馈 Tree Expansion）兼顾多样性破局与回溯，torch.cos 2.8×→3.05×，480 组合 & KernelBench [108] 100% 正确。", C_NAVY),
            ("为何废除多算子静态模板（Draft/Debug/Improve）改用通用算子：", "瓶颈在固定模板人为割裂纠缠的精度与性能问题；单一 Universal Operator 经动态提示 + 20 步工具链全盘统筹。", C_TEAL),
            ("两阶段条件检索 + 五列关系表 + GPU FaaS：", "避免 100+ 文档静态 RAG 挤爆上下文；SQL CTE 支撑多 Agent 并发、跨会话热启动（历史 >1.5× GEMM）与原子 Checkpoint；FaaS 消除加速器等 LLM 空转。", C_GREEN),
        ],
        font_size=8.8, space_after=3.2, line_spacing=1.12,
    )

    # Bottom-right: 5 Engineering Lessons + 6 Explicit Limitations
    add_card(s, 6.74, 4.24, 6.14, 2.78, "二、五大产线教训 × 论文坦承的六大不足（演进主轴）[40]", accent=C_AMBER, bg=C_SOFT_AMB, title_size=10.1)
    add_rich_bullets(
        s, 6.82, 4.59, 5.98, 2.38,
        [
            ("教训 1–3（防作弊 / 剖析失真 / 热回放）：", "前置 constraints/ 红线防偷调库；传统 Profiler 破坏 Hopper TMA 异步重叠倒逼 Triton MPP 编译器剖析；MTIA 暴露 asm[\"cpp\"] + replay_cpp() 免重编译排错。", C_RED),
            ("教训 4–5（跨硬件增益悬殊与 OOD 陷阱）：", "Conv1D 超人工 conv2d 在 H100 为 1.62×、MTIA v3 飙至 4.71×，但 OOD 形状反跌至 0.49–0.63×；基础 ATen（amax/div ~1.0×）天花板低，真 ROI 在非规则融合（Batch Event Truncate 9.8–14.5×、Andromeda >+60%）。", C_NAVY),
            ("六大坦承不足：", "① 树搜索偏串行未达千路无限宽度；② 局限于单算子（直接催生整图 ModelBlaster [70]）；③ 受限 Triton 难触裸机 PTX/MLIR；④ 仍需人工编手册待接执行 RL；⑤ OOD/AOT CI 集成缺口；⑥ 缺 Token 成本与碳足迹度量。", C_PURPLE),
        ],
        font_size=8.7, space_after=3.0, line_spacing=1.12,
    )
    set_notes(s, "彻底告别教科书式组件罗列！这一页直接还原 Meta 团队在 ISCA 2026 原文中的真实设计权衡：为什么否决纯 RL 与固定多算子模板、实战踩过哪些真坑（Hopper TMA 剖析失真、OOD 形状倒退 0.49-0.63x），以及论文坦承的六大不足（如单算子局部视野直接催生后续的 ModelBlaster [70]）。")

    # ------------------------------------------------------------------
    # SLIDE 4: CH.1-2 FORMAL DEFINITION, 5-LEVEL LADDER & TAXONOMY
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.1–2 · 理论与技术谱系", "RSI 形式化定义、五级自主性演进阶梯与五大关键技术体系", "溯源 Schmidhuber 哥德尔机 [102]，用五元组状态模型划清“有界自精炼 / 自演化 / 最小 RSI / 真正元改进”的严格学术边界 [1–4]", 4)

    add_picture_fit(
        s, FIG_DIR / "fig1_rsi_architecture.png",
        0.45, 0.98, 7.25, 4.68,
        caption="图 1：RSI 双层嵌套闭环机制、五层验证信号强度层级与 L1–L5 五级自主性演进图谱",
    )

    add_card(s, 7.86, 0.98, 5.02, 1.56, "形式化五元组演化状态模型 [1–4]", accent=C_NAVY, bg=C_SOFT_BLUE, title_size=10.2)
    add_text_box(
        s, 7.94, 1.32, 4.86, 0.30,
        "S(t) = (θ(t), H(t), M(t), V(t), U(t)) → S(t+1) = U(t)(S(t), E(t))",
        size=8.4, bold=True, color=C_NAVY, font=FONT_MONO, valign=MSO_ANCHOR.MIDDLE,
    )
    add_text_box(
        s, 7.96, 1.65, 4.80, 0.85,
        "• θ: 基础模型权重    • H: 脚手架/代码/工具链    • M: 跨代经验与谱系归档\n• V: 验证器与奖励信号    • U: 改进算子自身（L5 元改进核心靶点）\n闭环条件：改进须跨代持久化继承，且单位算力收益非退化 [1, 2, 102]。",
        size=8.7, color=C_TEXT, line_spacing=1.18,
    )

    add_card(s, 7.86, 2.68, 5.02, 4.32, "五大关键技术路线与防坍塌支柱", accent=C_TEAL, bg=C_WHITE, title_size=10.2)
    add_rich_bullets(
        s, 7.95, 3.04, 4.84, 3.90,
        [
            ("1. 参数层零数据自博弈 RLVR：", "AZR [8]、DeepSeek-R1-Zero [50] 与 TT-RSI [2] 以可执行验证器持续内化能力至权重 θ，突破人类语料上限。", C_NAVY),
            ("2. 非参数与 Harness 自指重写：", "Gödel Agent [11]、DGM [6]、Meta-Harness [13] 与 HyperAgents [71] 直接改写源码与元修改程序。", C_TEAL),
            ("3. AI-for-AI 架构与算法发现：", "AlphaEvolve [5]、ShinkaEvolve [12]、ASI-Arch [9] 与 AIDE² [7] 将算子、损失函数与科研流程纳入闭环。", C_GREEN),
            ("4. 五层验证信号强度层级 [2]：", "形式化证明（Lean 4）> 编译/真机剖析 > 多测例单测 > PRM > 弱裁判（警惕 RSIBench-Data 78.26% 过峰退化 [103]）。", C_AMBER),
            ("5. 环境与离线世界模型演化：", "Dream-RSI [104] 基于历史发现树离线回放仿真演化探索策略（冻结权重）；RQGM [10] 拉入评估器对抗共演化。", C_PURPLE),
        ],
        font_size=9.2, space_after=4.2, line_spacing=1.13,
    )

    add_kpi_strip(
        s, 0.45, 5.80, 7.25, 1.20,
        [
            ("85.8 → 39.9", "HCI 能力闭合度 [1]：封闭问答 85.8\n开放 Agent 仅 39.9（体验时代拐点）", C_NAVY),
            ("L1 → L5", "工业主力处于 L2–L3\nHyperAgents [71] / EvoX [69] 叩开 L5", C_PURPLE),
            ("58.3% → 78.3%", "首轮增益 58.3%（RSIBench [103]）\n过峰续搜退化率高达 78.3%", C_AMBER),
        ],
    )
    set_notes(s, "形式化五元组 S(t)=(θ,H,M,V,U) 源自 Schmidhuber 哥德尔机 [102] 的工程化演进。注意第 2.5 节对 Dream-RSI [104] 的精校：它并非改动权重，而是把历史搜索树转成离线可回放‘梦境仿真世界’，低成本并发演化上千种外层探索策略代码。")

    # ------------------------------------------------------------------
    # SLIDE 5: CH.3 & 4.10 CRITICAL DISTINCTION: RSI vs AGENT+GITHUB+DOCS+MEMORY
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.3 & 4.10 · 本质辨析（一）", "RSI vs. “Agent + GitHub + 设计文档 + 记忆管理”：框架化创新还是范式跃迁？", "正面回应核心工程质疑：承认当下 L2 约 80% 属软件架构框架化创新，同时划清 L3–L5 三重不可还原分水岭", 5)

    add_text_box(s, 0.45, 0.94, 7.55, 0.26, "七维本质代差对照：交互式 Agent 工程流 vs. 核心 RSI 闭环系统", size=10.4, bold=True, color=C_NAVY)
    add_table(
        s, 0.45, 1.23, 7.60, 5.75,
        [
            ["对比维度", "Agent + GitHub + 文档 + 记忆（Coding Agent）", "核心 RSI 闭环系统（L2 → L5）"],
            ["核心优化对象", "外部业务代码库与单次用户工单；Agent 自身能力冻结", "系统五元组 S(t)（自身策略/算子/评估器/基础权重 θ）"],
            ["Sniff Test 判据", "Anthropic 实证 [64, 77]：AI 写 80%–90%+ 代码仍由人主导架构与判断", "无人值守跨代演进，下一代系统自主超越上一代 [1]"],
            ["状态与记忆形态", "线性 Git 分支 + 文本设计文档 + RAG 检索摘要", "多岛 MAP-Elites 谱系树 + 结构化剖析/双见证知识库 [94]"],
            ["控制流与验证", "人机单轮对话驱动 + 轻量单测/Lint（易逃逸并发 Bug）", "多级刚性验证漏斗 + 真机剖析/消毒池 + 帕累托筛选"],
            ["计算负载画像", "推理解耦流：突发稀疏、高前缀 KV 复用（TraceLab [36]）", "四池强耦合流：长尾 Rollout + 真机压测占 70–90% 墙钟"],
            ["吞吐优化目标", "降低交互 TTFT / TPOT（人类等待体验优先）", "最大化单位算力有效能力发现率（吞吐×验证精度）"],
            ["安全与退化风险", "单次代码误改可通过人工 Code Review / PR 拦截", "78.26% 过峰退化 [103]、51% 静默改动盲区 [75] 与涌现失对齐 [65]"],
        ],
        [1.30, 3.10, 3.20],
        font_size=8.6,
    )

    add_card(s, 8.22, 0.98, 4.66, 1.56, "诚实定性：当下 L2 的“80% 软件架构创新”", accent=C_AMBER, bg=C_SOFT_AMB, title_size=10.3)
    add_text_box(
        s, 8.32, 1.35, 4.46, 1.12,
        "在冻结基座权重 θ 的工程 RSI（如早期 AlphaEvolve / OpenEvolve）中，约 80% 的真实增益确实源自将人类的‘实验记录、分支管理、并行算力池与自动化评测’彻底一般化与软件框架化——这是极其务实的系统工程红利，但尚未触及能力上限跃迁。",
        size=9.5, color=C_TEXT, line_spacing=1.18,
    )

    add_card(s, 8.22, 2.70, 4.66, 4.28, "跨越范式跃迁的“三重不可还原分水岭”", accent=C_NAVY, bg=C_WHITE, title_size=10.3)
    add_rich_bullets(
        s, 8.31, 3.08, 4.48, 3.82,
        [
            ("分水岭一 · 经验内化回权重 θ（L2 → L3）：", "当快环探索筛出的高质量代码/算子/推理轨迹持续经 RLVR 蒸馏回基础模型参数，系统彻底打破固定基座的推理与直觉天花板（KernelEvolve→CWM [40]、AZR [8]）。", C_NAVY),
            ("分水岭二 · 自改改进算子 U 与评估器 V（L3 → L5）：", "不再由人写死搜索超参、提示模板与评测脚本，而是让系统直接演化搜索策略源码（EvoX [69]）、元修改程序（HyperAgents [71]）与对抗测试生成器（RQGM [10]）。", C_PURPLE),
            ("分水岭三 · 倒逼底层硬件契约重构：", "当四池异步闭环、亚秒级 TB 权重热切、批次不变确定性内核与百万级 CoW 沙箱成为常态，仅靠上层软件编排已触及物理墙，必须从超节点与芯片层重构算力契约。", C_GREEN),
        ],
        font_size=9.4, space_after=6.0, line_spacing=1.17,
    )
    set_notes(s, "这一页直接回答了最尖锐的工程质疑：Anthropic S-1 已披露超过 90% 代码由 Claude 生成，但他们自己依然清醒承认这属于高自动化工程而非全自主 L5；真正的分水岭在于权重内化、元算子/评估器自改与底层硬件契约重构。")

    # ------------------------------------------------------------------
    # SLIDE 6: CH.5 RSI vs TRADITIONAL RL POST-TRAINING
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.5 · 本质辨析（二）", "RSI vs. 传统强化学习后训练（RLHF / 静态 RLVR）：同源流水线下的系统代差", "二者共享 Rollout–Reward–Update 计算骨架，为何 RSI 将传统 RL 的次要开销引爆为四大一级体系结构硬墙？", 6)

    add_picture_fit(
        s, FIG_DIR / "fig7_rl_posttrain_vs_rsi.png",
        0.45, 0.96, 12.43, 3.60,
        caption="图 7：传统强化学习后训练（RLHF / 静态 RLVR）vs. 递归自我改进（RSI）——六大范式跃迁与四大系统压力数量级放大对比",
    )

    cards = [
        ("硬墙 1：跨池 TB 级权重热重排", C_NAVY, C_SOFT_BLUE,
         "671B–2T MoE 权重达 0.67–2 TB，单 NIC 广播耗时数十秒且阻断 GPU 27% [16]；静态 NCCL 通信组故障后无法动态重连（SGLang #33522 [58] / Dynamo [59]），须转向 UCX P2P RDMA 与 Stable-VA Epoch 热切。"),
        ("硬墙 2：训推数值不一致（TIM）", C_RED, C_SOFT_RED,
         "传统短周期 RL 可靠强 KL 压制微小浮点归约偏差；长周期 MoE 闭环弱 KL 下偏差累积，VeXact [51] 实测 TIM 独立致奖励 280 步后从 0.574 崩至 0.255，须批次不变核 [49] + Keep Routing [50]。"),
        ("硬墙 3：长尾 Rollout 漂移空转", C_AMBER, C_SOFT_AMB,
         "最慢 1% 轨迹决定同步批 Makespan 且长度动态拉长；T = max(T_rollout, T_train) 下纯加推理卡仅获 1.2–1.3×，须 Partial Rollout [23] 与就绪度弹性重配（TideRL [22] 减等待 77.6%、提速 5.6×）。"),
        ("硬墙 4：高频回滚与百万沙箱", C_PURPLE, C_SOFT_PUR,
         "面对 RSIBench-Data 78.26% 过峰退化 [103] 须每步零开销快照（Checkmate [28] 提频 5–34.5×、重算降 80–97%），且验证侧承载十万级代码/真机沙箱（AWS Graviton [84] / Modal [61]）。"),
    ]
    bw = 2.98
    bgap = 0.17
    for i, (bt, bc, bbg, btxt) in enumerate(cards):
        bx = 0.45 + i * (bw + bgap)
        add_card(s, bx, 4.70, bw, 2.30, bt, accent=bc, bg=bbg, title_size=9.7)
        add_text_box(s, bx + 0.08, 5.04, bw - 0.16, 1.92, btxt, size=8.8, color=C_TEXT, line_spacing=1.14)

    set_notes(s, "很多工程师初看 RSI 会觉得它就是 GRPO/PPO 后训练。本页用四个硬核实证（SGLang #33522、VeXact 280步崩塌、TideRL 5.6x、Checkmate 34.5x）证明：动态内生任务、多代演化与长尾异构验证把传统 RL 的次要开销放大成了系统崩溃级硬墙。")

    # ------------------------------------------------------------------
    # SLIDE 7 (NEW): CH.6 MODEL-CENTRIC EQUIVALENCE & RSI-POST-TRAINING CONVERGENCE
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(
        s,
        "CH.6 · 本质辨析（三）",
        "模型参数视角再审视：参数型 RSI 与强化后训练是否无异？及四大融合路线",
        "正面承认单步梯度微观等价，用 16 篇 2025–2026 前沿论文论证五大模型级分水岭与双速融合演进 [127–142]",
        7,
    )

    add_picture_fit(
        s, FIG_DIR / "fig13_param_rsi_posttrain_convergence.png",
        0.45, 0.95, 8.80, 4.88,
        caption="图 13：模型参数视角下的等价性辨析与未来融合架构——微观梯度同构、五大模型级分水岭、诊断切换门与四大融合前沿 [127–142]",
    )

    add_card(s, 9.40, 0.95, 3.48, 4.88, "模型视角核心判断：为何必然融合？", accent=C_NAVY, bg=C_SOFT_BLUE, title_size=9.8)
    add_rich_bullets(
        s, 9.48, 1.32, 3.32, 4.44,
        [
            ("微观等价祛魅：", "单步更新 θ_(t+1) = θ_t + η∇J 完全同构，强化后训练正是参数型 RSI 的底层权重编译原语。", C_NAVY),
            ("信息论锐化上限 [127]：", "Yue 等人证实静态 RLVR 仅锐化 pass@1、大 k pass@k 反逊基座；唯有外环搜索发现支撑集外新策略再回灌蒸馏进 θ 方能扩界。", C_TEAL),
            ("失败谱与写看铁律 [142]：", "脚手架只修 F2/F3 过程失败，权重训练才攻克 F4 内容失败（28%→5%）；改“写”可内化，改“看”观测须留运行时。", C_GREEN),
            ("防倒退 × 持续锚定 [135, 137, 139]：", "演化脚手架下离线模仿强专家竟暴跌 −4~−30 分，须同策略单轮纠错（+8.2）；持续自蒸馏需防漂移，外环策略切换仅 2.1% 待破。", C_RED),
        ],
        font_size=8.7, space_after=5.2, line_spacing=1.15,
    )

    add_kpi_strip(
        s, 0.45, 5.95, 12.43, 1.06,
        [
            ("−4~−30 vs +8.2", "离线模仿强专家破坏协同适配\n同策略单轮纠错破局 [139]", C_RED),
            ("23.3% → 44.3%", "Harness-Zero 卸甲反超 41.7%\n推理 Token 狂降 27%–86% [140]", C_GREEN),
            ("+4.2–24.4 pp", "Stanford WHALE 小步高频交错\n精度/成本双胜串行两阶段 [138]", C_TEAL),
            ("2.1% vs +17.44", "1,338 轨迹揭 AI 后训练策略锁死\n单次人类转向即大幅反超 [137]", C_PURPLE),
        ],
    )
    set_notes(s, "新增独立第 6 章专页：正面回应‘站在模型参数角度，参数更新型 RSI 与强化后训练微调是否并无本质区别’的深层质疑——承认单步梯度等价，并用 16 篇 2025–2026 前沿研究讲清信息论锐化上限、失败谱与写看铁律、离线模仿倒退悖论及必然走向双速融合的四大路线。")

    # ------------------------------------------------------------------
    # SLIDE 7: CH.4.6-4.7 COMPUTING PARADIGM SHIFT & 6 RESEARCH DIRECTIONS
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.4.6–4.7 · 范式跃迁", "三代 AI 计算范式演进与 2024–2026 六大顶会计算系统前沿研究版图", "从“静态离线预训练”与“无状态在线推理”跃迁至“有状态、非平稳、异构四池强耦合闭环演化”", 8)

    add_picture_fit(
        s, FIG_DIR / "fig4_paradigm_shift.png",
        0.45, 0.96, 12.43, 3.82,
        caption="图 4：从传统大模型训练、传统推理到 RSI 闭环演化的三代计算范式跃迁与六大核心计算系统研究方向版图",
    )

    add_table(
        s, 0.45, 4.88, 12.43, 2.12,
        [
            ["前沿研究方向", "核心破解的系统痛点", "2024–2026 代表性顶会/前沿工作", "关键量化实证收益"],
            ["1. 异步解耦与弹性混部引擎", "同步批长尾气泡 + 阶段负载漂移空转", "veRL [19], AReaL [20], TideRL [22], Libra [66], Agent Lightning [88]", "吞吐提速 2.77×–5.6×；GPU 等待减 77.6%"],
            ["2. 长尾 Rollout 投机与部分截断", "1% 极长推理链阻塞整批与解码低效", "APRIL [23], SpecActor [24], StreamRL [21], ReclaimRL [25]", "长尾延迟削减 >40%，无效重算大幅下降"],
            ["3. 零开销跨池权重热重排", "TB 级 MoE 同步停机 + 静态 NCCL 脆弱", "WeightBridge [16], RollArt [56], RobustRL [55], TensorHub [27]", "跨池权重热切进入亚秒–秒级，支持节点动态容错"],
            ["4. 高密度 CoW 沙箱与程序感知 KV", "十万并发沙箱内存墙 + 工具等待重算", "VenusRL [15], DistRS [30], Mooncake [32], Continuum [34], TraceLab [36]", "CoW 降沙箱成本 89%；Mooncake 长上下文 +525%"],
            ["5. 确定性训推核与每步零开销快照", "MoE TIM 策略崩塌 + 过峰退化高频回滚", "VeXact [51], Thinking Machines [49], Checkmate [28], CloudMatrix [37]", "消除 TIM 崩塌；快照提频 5–34.5×、AIV 提速 13.6×"],
        ],
        [2.38, 2.85, 3.92, 3.28],
        font_size=8.2,
    )
    set_notes(s, "这张图与下方矩阵汇总了 EuroSys'25、NeurIPS'25、FAST'25、NSDI'26、ISCA'26 等计算机系统顶会正在集中攻坚的 RSI 基础设施方向，均已与正文 122 篇参考文献精确锚定。")

    # ------------------------------------------------------------------
    # SLIDE 8: CH.4.2-4.5 FIRST-PRINCIPLES QUANTITATIVE HARDWARE ANALYSIS
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.4.2–4.5 · 第一性原理", "超节点、芯片、互联与通算的第一性原理定量推导（多源一线实证）", "告别“纯观点论述”：用 18×–36× 带宽剪刀差、MoE 同步下界与 250 TB 沙箱内存墙定量证明体系结构刚需", 9)

    add_picture_fit(
        s, FIG_DIR / "fig3_supernode_profile.png",
        0.45, 0.96, 7.18, 4.66,
        caption="图 3：Coding Agent vs. RSI 六维计算系统负载画像对比及 2025–2026 主流超节点架构能力映射",
    )

    add_card(s, 7.80, 0.96, 5.08, 1.88, "定量推导 1：18×–36× 带宽剪刀差与超节点刚需", accent=C_NAVY, bg=C_SOFT_BLUE, title_size=10.0)
    add_rich_bullets(
        s, 7.88, 1.30, 4.92, 1.50,
        [
            ("带宽剪刀差：", "GB200 NVLink 5（900 GB/s 单向）vs. 400G NIC（50 GB/s）差 18×；Vera Rubin NVLink 6 达 3.6 TB/s（+SHARP 减 50% All-Reduce）vs. 800G NIC 差 36× [52, 53]。", C_NAVY),
            ("系统级突围实证：", "NVL72 / CloudMatrix 384（384 芯全光互联 [54]）/ Atlas 950 SuperPoD（8,192 芯 16 PB/s、128B 细粒度访存 [57]）；Liao [60] 论证 UnifiedBus 相对分级以太网的协议减载收益。", C_TEAL),
        ],
        font_size=8.8, space_after=2.8, line_spacing=1.12,
    )

    add_card(s, 7.80, 2.96, 5.08, 1.92, "定量推导 2：跨池权重同步下界与静态 NCCL 失效", accent=C_AMBER, bg=C_SOFT_AMB, title_size=10.0)
    add_rich_bullets(
        s, 7.88, 3.30, 4.92, 1.54,
        [
            ("耗时下界：", "671B–2T MoE 单次 BF16/FP8 参数达 0.67–2 TB；经单 400G NIC（有效 ~45 GB/s）串行广播耗时 15–45 秒，实测阻断 GPU 算力高达 27% [16, 56]。", C_AMBER),
            ("线上故障铁证：", "SGLang Issue #33522 [58] 与 NVIDIA Dynamo Known Issues [59] 均证实静态 NCCL 通信组在弹性扩缩与长周期故障下难以无损重连，须转向 UCX/NIXL P2P RDMA。", C_RED),
        ],
        font_size=8.8, space_after=2.8, line_spacing=1.12,
    )

    add_card(s, 7.80, 5.00, 5.08, 2.00, "定量推导 3：通算第一瓶颈是物理内存而非核数", accent=C_GREEN, bg=C_SOFT_GRN, title_size=10.0)
    add_rich_bullets(
        s, 7.88, 5.34, 4.92, 1.62,
        [
            ("百万并发沙箱与云端铁证：", "DeepSeek 38 万并发沙箱耗 250 TB DRAM [15]；Modal 支撑百万并发 [61]；Amazon CEO Andy Jassy Q3 财报直指“后训练/RL/Agent 工具主要跑在 Graviton CPU 上”[84]。", C_GREEN),
            ("CoW 降本 89%：", "ETH Zurich [29] 实测静态微虚拟机平均内存利用率仅 ~8% 却占非 GPU 成本 >60%；DistRS [30] 页表 CoW 直降 89% 内存开销，呼应 Vera CPU 1.5 TB 一致内存 [52]。", C_NAVY),
        ],
        font_size=8.7, space_after=2.8, line_spacing=1.12,
    )

    add_kpi_strip(
        s, 0.45, 5.78, 7.18, 1.22,
        [
            ("18×–36×", "Scale-Up vs. Scale-Out\n物理带宽剪刀差 [52, 53]", C_NAVY),
            ("27% GPU", "TB 级 MoE 同步停机阻断\n逼出亚秒级热重排 [16]", C_AMBER),
            ("250 TB / -89%", "38 万并发沙箱 DRAM 墙\nCoW 共享降本 89% [30, 84]", C_GREEN),
        ],
    )
    set_notes(s, "这一页把所有对超节点、组网和通算的判断全部钉死在第一性原理物理公式与一线工程实证上，并新增了 Amazon Q3 财报 Andy Jassy 原话对通算瓶颈的云厂商级背书。")

    # ------------------------------------------------------------------
    # SLIDE 9: INTRA-SUPERNODE DUAL HETEROGENEITY (COMPUTE CHIP x STORAGE MEDIA)
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CORE ARCHITECTURE INSIGHT", "深远影响：RSI 如何倒逼超节点域内“计算芯片异构”与“存储介质异构”？", "跳出纯同构 GPU 堆叠与纯 HBM 堆叠思维——从 RSI 四池负载与四数量级冷温热数据分层推演下一代超节点蓝图", 10)

    add_card(s, 0.45, 0.98, 6.08, 6.00, "视角一：驱动超节点域内“计算芯片异构”的双重 RSI 力量", accent=C_NAVY, bg=C_WHITE, title_size=11.0)
    add_rich_bullets(
        s, 0.56, 1.36, 5.86, 2.38,
        [
            ("驱动力 A（四池负载天然分化，纯同构高价卡极度不经济）：", "同一 RSI 闭环高频交替执行四类截然不同的计算——高算力密度梯度更新、访存受限长尾 Decode、强分支编译/消毒/静态过滤（AWS Graviton [84] / CANNBot-RSI 零 NPU 锁 [92]）及高频 RDMA 编排。全用顶级训练卡承载十万级编译与解码既浪费 TCO 又严重空转。", C_NAVY),
            ("驱动力 B（RSI 自身反哺压低专有芯片生态门槛）：", "KernelEvolve [40] / ModelBlaster [70] 已实证 RSI 可直接读取私有硬件手册并自动合成跨 MTIA / AMD / Adreno 的超专家内核；华为 CANNBot-RSI [92] 面向 910B/950PR/DT 参数化约束，软件壁垒骤降正反馈加速域内芯片异构化！", C_PURPLE),
        ],
        font_size=9.4, space_after=4.8, line_spacing=1.15,
    )
    add_text_box(s, 0.58, 3.80, 5.80, 0.25, "下一代 RSI 超节点 Scale-Up 一致域内的四类异构芯片协同分工：", size=9.6, bold=True, color=C_TEAL)
    chips = [
        ("训推双栖主计算芯", "批次不变确定性内核（抑制 TIM）\nMoE 梯度更新 + 高精度 Prefill", C_NAVY, C_SOFT_BLUE),
        ("专精解码 / DSA 加速核", "超高 HBM 带宽/低功耗比\n承接长尾 Rollout 与投机解码", C_TEAL, C_SOFT_TEAL),
        ("高内存带宽通算 CPU", "Vera 1.5TB 一致内存 / Graviton\n百万 CoW 沙箱与零锁卡静态过滤", C_GREEN, C_SOFT_GRN),
        ("硬件卸载 DPU / RDMA 引擎", "零主机 CPU 干预的 UCX/NIXL\n权重热重排、IBGDA 与故障自愈", C_AMBER, C_SOFT_AMB),
    ]
    for idx, (ct, cd, cc, cbg) in enumerate(chips):
        r, c = divmod(idx, 2)
        bx = 0.58 + c * 2.94
        by = 4.10 + r * 1.34
        add_rect(s, bx, by, 2.82, 1.22, fill=cbg, border=cc, border_pt=1.0, rounded=True)
        add_text_box(s, bx + 0.10, by + 0.08, 2.62, 0.28, ct, size=9.8, bold=True, color=cc)
        add_text_box(s, bx + 0.10, by + 0.38, 2.62, 0.78, cd, size=8.7, color=C_TEXT, line_spacing=1.18)

    add_card(s, 6.76, 0.98, 6.12, 6.00, "视角二：驱动超节点域内“存储介质异构”的四数量级冷温热分层", accent=C_TEAL, bg=C_WHITE, title_size=11.0)
    add_text_box(
        s, 6.88, 1.36, 5.88, 0.72,
        "核心物理矛盾：单次 RSI 演化闭环内，数据访问时延跨度从纳秒（ns）延展至亚毫秒（sub-ms），容量需求跨度从百 GB 延展至数百 TB。单靠堆叠昂贵 HBM 在封装与成本上完全不可持续，单靠远端网络存储又打穿亚秒级权重热切与每步快照 SLO。",
        size=9.5, color=C_TEXT, line_spacing=1.17,
    )

    tiers = [
        ("L0 极热层（ns 级 · 数 TB/超节点）", "片上 SRAM + HBM3e / HBM4",
         "承载在线前/反向激活值、MoE EP All-to-All 瞬时缓冲、当前激活步梯度与最高频权重分片。", C_RED, C_SOFT_RED),
        ("L1 温热大容量层（μs 级 · 数十–数百 TB）", "一致池化 DRAM / CXL / LPDDR5X 扩展层",
         "承载长尾多轮 Agentic 共享前缀 KV Cache、多岛演化常驻热切权重副本（免 TB 级重复加载）及十万级 CoW 微虚拟机沙箱页表。", C_NAVY, C_SOFT_BLUE),
        ("L2 冷温持久归档层（sub-ms 级 · PB 级）", "高 IOPS 池化 SCM / NVMe（RDMA）",
         "承载每步增量 Delta 权重快照（Checkmate 防过峰回滚 [28]）、百万级验证轨迹经验池、跨代程序谱系与硬件 PMU 遥测归档。", C_GREEN, C_SOFT_GRN),
    ]
    for i, (t_head, t_media, t_desc, t_col, t_bg) in enumerate(tiers):
        ty = 2.18 + i * 1.34
        add_rect(s, 6.88, ty, 5.88, 1.22, fill=t_bg, border=t_col, border_pt=1.0, rounded=True)
        add_rect(s, 6.88, ty, 0.10, 1.22, fill=t_col, border=None)
        add_text_box(s, 7.06, ty + 0.06, 3.05, 0.28, t_head, size=9.5, bold=True, color=t_col)
        add_text_box(s, 10.05, ty + 0.06, 2.65, 0.28, t_media, size=8.8, bold=True, color=C_TEXT, align=PP_ALIGN.RIGHT)
        add_text_box(s, 7.06, ty + 0.36, 5.62, 0.80, t_desc, size=8.9, color=C_TEXT, line_spacing=1.15)

    add_rect(s, 6.88, 6.26, 5.88, 0.60, fill=C_NAVY, border=None, rounded=True)
    add_text_box(
        s, 7.00, 6.30, 5.64, 0.52,
        "终极演进方向：超节点域内“统一编址 × 软硬协同分层调度”——让数据按演化热力自动在 SRAM/HBM ↔ CXL/一致 DRAM ↔ SCM/NVMe 零拷贝流转。",
        size=9.0, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.15,
    )
    set_notes(s, "这是本报告在计算机体系结构维度最具前瞻性的一页：RSI 不仅消费异构算力，还通过自动跨芯片写算子（KernelEvolve/ModelBlaster/CANNBot-RSI）反哺加速超节点域内芯片异构化；同时四数量级冷温热跨度必然催生统一编址的多级介质异构栈。")

    # ------------------------------------------------------------------
    # SLIDE 10: CH.4.8 PRODUCTION ANATOMY — DISTRIBUTED MOE INFERENCE RSI
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.4.8 · 生产任务解剖", "端到端生产解剖：基于 ShinkaEvolve / AlphaEvolve 优化分布式 MoE 推理", "破除“RSI 很省算力”的错觉：KB 级代码补丁触发 TB 级真机压测，嵌套评估池吃掉 80%–90%+ 墙钟", 11)

    add_picture_fit(
        s, FIG_DIR / "fig5_shinkaevolve_inference_rsi.png",
        0.45, 0.96, 12.43, 3.82,
        caption="图 5：ShinkaEvolve / AlphaEvolve 优化分布式 MoE 推理系统的软件架构、三级漏斗数据流、四层存储栈与核心系统瓶颈全景",
    )

    add_table(
        s, 0.45, 4.90, 12.43, 2.10,
        [
            ["生产系统维度", "核心运行机制与资源消耗画像", "当前首要硬瓶颈", "前沿破局工程方案"],
            ["算力分布（AI vs. 压测）", "LLM 变异占 <10% 成本；多机嵌套真机压测占 80%–90%+ 墙钟、75%+ 成本", "TB 级模型权重反复冷加载与多机重启耗时（分钟级）", "常驻权重引擎 + 动态热切 Patch / 增量算子重载"],
            ["三级级联验证漏斗", "L0 静态/AST/防作弊 → L1 单机小流量微测 → L2 多机全量生产 Trace 压测", "低精度代理指标误杀真优解，或被 Reward Hacking 钻空子", "分离权限（Separation of Powers [42]）+ 多指标帕累托约束"],
            ["四层核心存储栈", "常驻权重/KV 池 + 编译缓存 + 多岛 MAP-Elites 谱系库 + PMU 遥测归档", "海量失败轨迹与编译产物膨胀，故障节点污染集群状态", "带外硬件自愈控制面（StageBreaker [31]）+ 亚秒级租约回收"],
            ["端到端演化周期", "单轮全量压测需在数十秒内完成，方可支撑日均千级有效候选迭代", "跨机 CUDA Hang / 死锁拖死整批演化进度", "物理隔离看门狗 + 异步任务抢占，单轮压测压至数十秒"],
        ],
        [2.05, 3.85, 3.15, 3.38],
        font_size=8.3,
    )
    set_notes(s, "这一页从真实工业落地的视角拆解分布式 MoE 推理优化：决定 RSI 能不能在生产环境跑起来的，从来不是 LLM 写代码够不够快，而是能不能通过常驻权重热切、三级漏斗和带外自愈，把一次多机真机压测从 15 分钟压到 30 秒以内。")

    # ------------------------------------------------------------------
    # SLIDE 11: CH.4.9 PRACTICAL SCENARIO — GPU MOE + KV SCHEDULER & PROTOTYPE
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.4.9 · 实战场景与原型", "GPU MoE + KV 混合调度：Hermes Agent vs. RSI 五面改造与原型", "针对高并发 GPU Kernel 反复改出 Heisenbug 的真实痛点，给出架构重构方案并在仓库完成零依赖原型闭环验证", 12)

    add_picture_fit(
        s, FIG_DIR / "fig6_hermes_vs_rsi_moe_kv.png",
        0.45, 0.96, 7.38, 4.46,
        caption="图 6：GPU MoE + KV Cache 混合流量调度系统研发对比——Hermes [46] 人机交互循环 vs. 红蓝对抗并发安全 RSI 五面架构",
    )

    add_card(s, 8.00, 0.96, 4.88, 3.56, "痛点根因与 RSI 五面并发安全架构改造", accent=C_NAVY, bg=C_WHITE, title_size=10.2)
    add_rich_bullets(
        s, 8.08, 1.32, 4.72, 3.14,
        [
            ("为何 Hermes 交互循环根治不了并发 Bug？", "KB 级同步 MoE All-to-All 与 MB 级异步 KV 传输剧烈争抢 SM/HBM/PCIe/NIC；低并发单测系统性放过弱内存序竞态、IBGDA Doorbell 乱序与隐蔽死锁 [43–45]。", C_RED),
            ("面 1–2 · 形式化契约 + PTX 静态门禁（Stage 0）：", "TLA+ 无死锁规约 + 不可变区保护，AST/PTX 静态拦截缺失 fence.acq_rel.sys 与 cp.async 屏障失衡。", C_NAVY),
            ("面 3–4 · 红蓝冲突注入 + 独立 Sanitizer 消毒池：", "引入 RQGM [10] 红军注入极端 PCIe 抖动与热点专家冲突；因 compute-sanitizer 慢化 10×–50×，必须物理剥离专设“消毒算力池”与 NVLink/RDMA 物理通道解耦。", C_TEAL),
            ("面 5 · 多岛帕累托归档 + veRL 轨迹回流：", "在延迟、吞吐、显存与零竞态四维前沿筛选精英，并导出 RLVR 训练轨迹反哺权重。", C_GREEN),
        ],
        font_size=9.0, space_after=3.8, line_spacing=1.13,
    )

    add_card(s, 8.00, 4.66, 4.88, 2.34, "开源原型实测（prototype/moe_kv_rsi_scheduler）", accent=C_GREEN, bg=C_SOFT_GRN, title_size=10.0)
    add_rich_bullets(
        s, 8.08, 5.00, 4.72, 1.94,
        [
            ("工程完整度：", "纯 Python 标准库零强制依赖，含 TLA+ 规约、EVOLVE-BLOCK CUDA 骨架、S0–S3 四级漏斗与红蓝对抗引擎。", C_GREEN),
            ("5/5 自动化单测全过（0.014s）：", "实测精准拦截不可变区篡改、缺失系统级栅栏、cp.async 失衡及高抖动共享 PCIe Heisenbug，15 代演化帕累托前沿显著超越 Hermes 基线。", C_NAVY),
        ],
        font_size=9.0, space_after=4.0, line_spacing=1.14,
    )

    add_kpi_strip(
        s, 0.45, 5.58, 7.38, 1.42,
        [
            ("10×–50×", "compute-sanitizer 慢化倍率\n倒逼独立物理消毒算力池", C_RED),
            ("NVLink ⊥ RDMA", "物理通道彻底解耦\n消除 MoE 与 KV 互扰 [45]", C_TEAL),
            ("5 / 5 PASS", "仓库配套原型全量验证\n自动导出 veRL RLVR 轨迹", C_GREEN),
        ],
    )
    set_notes(s, "这一页直接回应了 GPU MoE+KV 调度系统的实战痛点：把并发安全从‘事后人肉排查 Heisenbug’改造成‘Stage 0 PTX 不变量门禁 + Stage 1 独立消毒算力池 + 红军极端冲突注入’的不可绕过演化门槛，并已在仓库交付零依赖可运行原型。")

    # ------------------------------------------------------------------
    # SLIDE 12 (NEW): CH.4.11 FROM KERNELEVOLVE TO COMMEVOLVE (COLLECTIVE LIBS)
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(
        s,
        "CH.4.11 · 通信库架构扩展",
        "从 KernelEvolve 到 CommEvolve：面向分布式通信库的 AI 优化分析系统",
        "覆盖加速单元驾驭 × 链接/QP 数量 × 报文聚合 × 通信算法 × 流量拓扑五大维度，攻克单卡算子到多机状态机的六大架构断层 [40, 113–122]",
        13,
    )

    add_picture_fit(
        s, FIG_DIR / "fig11_commevolve_architecture.png",
        0.45, 0.94, 12.43, 4.10,
        caption="图 11：KernelEvolve → CommEvolve 全栈演进架构——六大架构跃迁、四平面因果归因（CommAnalyzer）、双速分层协同演化器、五大优化靶点与三级防死锁门禁",
    )

    add_card(s, 0.45, 5.14, 6.08, 1.90, "相比单卡 KernelEvolve 必经的六大架构改进（表 3H）", accent=C_NAVY, bg=C_WHITE, title_size=9.7)
    add_rich_bullets(
        s, 0.53, 5.47, 5.92, 1.52,
        [
            ("① 防死锁三级门禁 + Gang 集群池：", "Stage 0 静态环路/Credit 校验 → Stage 1 LogGP-拥塞仿真 → Stage 2 带 GEMM 重叠与背景流注入的真机池 + NIC Watchdog Reset。", C_RED),
            ("② 四平面因果归因 + 双速协同演化：", "Kernel / NIXT [120] / mlx5 / INT 四平面“先归因后变异”；快环秒级热更 Tuner/MSCCL++ DSL，慢环分钟级合成定制设备核。", C_TEAL),
            ("③ 分段帕累托适应度 + 三维图谱库：", "扣减 SM 税与 PFC 拥塞罚项产出全尺寸分段策略表，消除 OOD 退化；10 列拓扑指纹库支持新集群零调参热启动。", C_NAVY),
        ],
        font_size=8.4, space_after=2.2, line_spacing=1.10,
    )

    add_card(s, 6.72, 5.14, 6.16, 1.90, "五大通信效率维度 × 前沿实证锚点（表 3I）[113–122]", accent=C_TEAL, bg=C_SOFT_TEAL, title_size=9.7)
    add_rich_bullets(
        s, 6.80, 5.47, 6.00, 1.52,
        [
            ("加速单元 & 链接 QP：", "动态仲裁 SM / NVLS multimem / CE-SDMA [117] / IBGDA-GIN [114] / UCCL-EP [121] / DIC [122]；严控 RNIC SRAM 数千 QP 缓存红线防抖动 [115]。", C_NAVY),
            ("报文聚合 & 通信算法：", "联合调优 LL/LL128/Simple、BUFFSIZE、Doorbell 批间隔（32-WQE vs 4-msg [114]）与 MTU/MPS；快环演化 NVLS+PAT [118]/MSCCL++ 3.8× [113]/TACCL [116]，慢环算通融合。", C_PURPLE),
            ("流量拓扑 & 路由拥塞：", "物理图自动发现 + ECMP 碰撞规避 vs. 自适应路由 AR + DCQCN/ECN 防 PFC 暂停风暴 + 背景争用感知动态调优 [119]。", C_GREEN),
        ],
        font_size=8.4, space_after=2.2, line_spacing=1.10,
    )
    set_notes(s, "新增第 4.11 节 CommEvolve 专页：正面回答‘如何把单卡 KernelEvolve 扩展成分布式通信库优化分析系统’，点明多机死锁状态机、RNIC QP 缓存抖动、SM 争抢税、洁净室过拟合等六大断层，并用四平面因果归因 + 双速协同演化器串联五大通信优化维度。")

    # ------------------------------------------------------------------
    # SLIDE 13: CH.6.1 FLAGSHIP ARCHITECTURE (1) — SHINKAEVOLVE (ICLR 2026)
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.7.1 · 原文深剖（一）", "Sakana AI ShinkaEvolve（ICLR 2026）：架构权衡、反直觉消融与四大局限", "直连 arXiv:2509.19349 [12] Sec. 5–6：拆解为何弃用 Best-of-N/贪心爬山、Embedding 去重真相与固定超参瓶颈", 14)

    add_picture_fit(
        s, ORIG_DIR / "orig_shinkaevolve_arch.png",
        0.45, 0.96, 12.43, 3.30,
        caption="原图 7-A：ShinkaEvolve 完整六模块演化闭环（左）及 Circle Packing 样本效率横评——仅 ~150 次评估达 2.6360 超越 AlphaEvolve 与万次样本 LLM4AD（引自 ICLR 2026, arXiv:2509.19349, Fig. 1 [12]）",
    )

    add_card(s, 0.45, 4.40, 6.26, 2.60, "架构权衡与 Sec. 5 三轴消融证据 [12, 67]", accent=C_GREEN, bg=C_WHITE, title_size=10.0)
    add_rich_bullets(
        s, 0.53, 4.74, 6.10, 2.22,
        [
            ("为何弃 Best-of-N 与贪心爬山：", "Fig. 7 消融证实 Best-of-N 缺历史反馈收敛最差，贪心爬山早熟平台化；唯有兼顾适应度与后代稀缺度的 Weighted Sampling 全程稳健攀升。", C_NAVY),
            ("为何用 Bandit 动态路由多模型：", "Bandit 集成持续优于单模型（GPT-5-nano）与固定均匀集成，自适应匹配前期广度试错与后期深度重构的动态模型需求。", C_TEAL),
            ("最反直觉教训（Embedding vs. LLM 裁判）：", "代码 Embedding 余弦相似度拒绝（>0.95）已扛起绝大部分样本效率跃升（压至传统 1%–10%），叠加 LLM-as-a-Novelty-Judge 仅带来边际增益！", C_AMBER),
        ],
        font_size=8.9, space_after=3.4, line_spacing=1.12,
    )

    add_card(s, 6.88, 4.40, 6.00, 2.60, "MoE 发现实证 × 作者 Sec. 6 坦承的四大局限 [12]", accent=C_NAVY, bg=C_SOFT_BLUE, title_size=10.0)
    add_text_box(
        s, 6.98, 4.74, 5.80, 0.30,
        "L_imb = (1/2) Σ |f_(ℓ,i) - 1/N_E|   |   r = -(L_CE + L_imb)",
        size=9.2, bold=True, color=C_NAVY, font=FONT_MONO,
    )
    add_rich_bullets(
        s, 6.98, 5.08, 5.80, 1.88,
        [
            ("核心战绩：", "MoE LBL 30 代超越 DeepSeek（低效路由 -5.81%、7 基准 +1.73%、零改泛化 5× MoE）；AIME 7 次查询达 Pareto 最优并跨模型迁移。", C_GREEN),
            ("局限 1–2（直指下代演进）：", "探索–利用超参固定缺乏跨领域自动调控（直接催生 AdaEvolve [41] / EvoX [69]）；目标函数与评估器仍需人类专家手工编写。", C_RED),
            ("局限 3–4（商业与场景边界）：", "严格局限于明确数值标量目标域；多轮调用前沿闭源模型 API 成本仍是阻碍开源民主化的现实门槛。", C_PURPLE),
        ],
        font_size=8.8, space_after=3.0, line_spacing=1.12,
    )
    set_notes(s, "本页按去教科书化标准重构 ShinkaEvolve：重点讲清 Fig. 7 消融中最反直觉的一手教训——廉价代码 Embedding 去重（>0.95）已贡献绝大部分增益，昂贵 LLM 评新颖性仅边际提升，并用 Sec. 6 固定超参局限自然引出下页 AdaEvolve 与 EvoX。")

    # ------------------------------------------------------------------
    # SLIDE 14: CH.6.2 FLAGSHIP ARCHITECTURES (2) — ALPHAEVOLVE, ADAEVOLVE & EVOX
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.7.2 · 原文深剖（二）", "程序演化三代权衡：AlphaEvolve → AdaEvolve → EvoX（消融、成本与局限）", "三张官方原图同屏对照：揭示“数月级自举祛魅”、“L3 元策略命门”与“不足 1 美元打破静态策略饱和”的一手实证", 15)

    w3 = 4.02
    g3 = 0.185
    add_picture_fit(s, ORIG_DIR / "orig_alphaevolve_arch.png", 0.45, 0.95, w3, 2.68,
                    caption="原图 7-B：AlphaEvolve（arXiv:2506.13131, Fig. 2 [5]）")
    add_picture_fit(s, ORIG_DIR / "orig_adaevolve_arch.png", 0.45 + w3 + g3, 0.95, w3, 2.68,
                    caption="原图 7-C：AdaEvolve（arXiv:2602.20133, Fig. 1 [41]）")
    add_picture_fit(s, ORIG_DIR / "orig_evox_arch.png", 0.45 + 2 * (w3 + g3), 0.95, w3, 2.68,
                    caption="原图 7-D：EvoX（arXiv:2602.23413, Fig. 1 [69]）")

    c_specs = [
        ("AlphaEvolve：五维消融与周期祛魅 [5]", C_NAVY, C_WHITE,
         [
             ("五维消融 + 建模偏置：", "去演化/去上下文/去元提示/退化单函数/仅小模型全线塌缩；作者点出构造性函数隐含对称偏置，难张量仍受益于人类注入随机性种子。", C_NAVY),
             ("生产实证：", "破 Strassen 56 年纪录、Borg +0.7%、Gemini 矩阵乘 +23%、FlashAttention XLA +32.5%、Verilog 母语补丁获硬件团队采纳。", C_GREEN),
             ("Sec. 6 坦承局限：", "对自身底座增益仍属“温和”，反馈至下代闭环周期长达数月级；受限廉价自动评估器，自然科学与 LLM-as-Judge 未优化。", C_RED),
         ]),
        ("AdaEvolve：L3 命门与地形分化 [41]", C_TEAL, C_SOFT_BLUE,
         [
             ("拒固定 30/70 与轮询：", "类 AdaGrad 信号 G_t^(k) 联动 L1 局部探索、L2 全局归一化 Bandit+动态创岛与 L3 System-2，零手调横扫 185 题（2.636 破 2.541）。", C_NAVY),
             ("Sec. 4.5–4.6 消融惊喜：", "移除 L3 Meta-Guidance 崩塌最惨（Circle Packing 第 15 轮注入 SLSQP 才破平台）；Signal 靠 L2 Bandit，Circle 靠 L1 收缩。", C_AMBER),
             ("方法边界：", "仅用标量分数驱动人工写死的 AdaGrad 律，无法改写搜索策略代码本身 → 直接催生右侧 EvoX。", C_RED),
         ]),
        ("EvoX：策略源码演化与成本颠覆 [69]", C_PURPLE, C_SOFT_PUR,
         [
             ("破固定策略早熟饱和：", "Heilbronn 消融证实 Beam/Best-of-N/Top-K/MAP-Elites 初始化全早熟饱和；EvoX 依种群状态改写 Python 策略源码并配 log(1+s)/√W 防刷分。", C_PURPLE),
             ("Sec. 6.4 成本实证：", "GPT-5 达 >0.031 仅耗 <1 美元（vs. Shinka 7.6 / OpenEvolve 15.4 美元），打破 GEPA 在 0.0323 死锁冲至 0.0339。", C_GREEN),
             ("App. B.1 边界警示：", "主动警示 ARC-AGI-2 测试时演化模糊训测隔离边界，且强依赖强模型与种群状态描述符。", C_RED),
         ]),
    ]
    for i, (ct, cc, cbg, items) in enumerate(c_specs):
        cx = 0.45 + i * (w3 + g3)
        add_card(s, cx, 3.76, w3, 3.24, ct, accent=cc, bg=cbg, title_size=9.7)
        add_rich_bullets(s, cx + 0.08, 4.10, w3 - 0.16, 2.86, items, font_size=8.5, space_after=3.2, line_spacing=1.12)

    set_notes(s, "本页按一手权衡重构三代程序演化：AlphaEvolve 祛魅了‘瞬间自举’神话（反馈周期实为数月级）；AdaEvolve 消融证实 L3 System-2 注入 SLSQP 才是破局命门；EvoX 在 GPT-5 下以不足 1 美元击穿静态策略早熟平台。")

    # ------------------------------------------------------------------
    # SLIDE 15: CH.6.3 FLAGSHIP ARCHITECTURES (3) — HYPERAGENTS & AREAL
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.7.3 · 原文深剖（三）", "HyperAgents（元迁移铁证与成本账）× AReaL（同步双死因与工程妥协）", "直连 arXiv:2603.19461 [71] 与 NeurIPS'25 arXiv:2505.24298 [20] 消融/附录，揭示 L5 元自改与全异步 RLVR 的真实代价与边界", 16)

    hw = 6.08
    add_picture_fit(s, ORIG_DIR / "orig_hyperagents_arch.png", 0.45, 0.96, hw, 2.82,
                    caption="原图 7-E：DGM（上）vs. DGM-HyperAgents（下）架构本质对比（Meta AI, arXiv:2603.19461, Fig. 1 [71]）")
    add_card(s, 0.45, 3.88, hw, 3.12, "Meta AI HyperAgents：元迁移消融铁证、Token 账与四大局限 [71]", accent=C_PURPLE, bg=C_SOFT_PUR, title_size=9.7)
    add_rich_bullets(
        s, 0.54, 4.21, hw - 0.18, 2.74,
        [
            ("一剑封喉的迁移消融（App. transfer-ablation）：", "奥数评分 50 轮迁移中位数 imp@50：无迁移 0.000、仅迁 Task 仅 0.100（波动 0–0.56）、仅迁 Meta Agent 即飙至 0.620（几近追平全迁 0.630）——定量铁证复利源于元机制！", C_PURPLE),
            ("精确 Token 成本账（App. cost-estimate）：", "100 轮演化自改耗 ~33M + 评测耗 ~50.6M = 约 83.6M Tokens（Polyglot 单轮 0.89M / Paper Review 0.5M）。", C_AMBER),
            ("作者坦承四大局限（App. limitations）：", "① 固定任务分布致数百轮即撞平台期；② 评估器/冻结闭源基座/外环选择仍在可编辑边界外；③ 按轮数而非等 Token 计量；④ 评审拟合历史录用先验。", C_RED),
        ],
        font_size=8.6, space_after=3.2, line_spacing=1.12,
    )

    rx = 6.80
    add_picture_fit(s, ORIG_DIR / "orig_areal_arch.png", rx, 0.96, hw, 2.82,
                    caption="原图 7-F：AReaL 全异步解耦 RL 系统架构（NeurIPS 2025, arXiv:2505.24298, Fig. 1 [20]）")
    add_card(s, rx, 3.88, hw, 3.12, "AReaL：同步双死因、弃 EMA 务实妥协与异步算法边界 [20]", accent=C_AMBER, bg=C_SOFT_AMB, title_size=9.7)
    add_text_box(
        s, rx + 0.10, 4.20, hw - 0.20, 0.28,
        "陈旧度准入：⌊(N_r - 1)/B⌋ ≤ i + η  (码 η=4, 数 η=8)  |  可中断提速 +12%/+17%",
        size=8.7, bold=True, color=C_AMBER, font=FONT_MONO,
    )
    add_rich_bullets(
        s, rx + 0.10, 4.50, hw - 0.20, 2.44,
        [
            ("同步 RL 双死因（Sec. 3.2）：", "不仅因长尾序列产生气泡，更因多卡切分摊薄单卡解码 Batch Size，把解码打入 Memory-IO-Bound 墙导致堆卡不提速；64×8 H800 全异步提速 2.77×。", C_NAVY),
            ("工程权衡揭秘（Sec. 5.2）：", "高 η 需 Decoupled PPO 解耦 π_behav 与 π_prox；因 LRM 维护 EMA 参数拷贝代价不可接受，务实改用步前参数并重算 Token logprobs 守住精度。", C_TEAL),
            ("开放边界（App. C.4）：", "意外测得 RLOO 异步陈旧度容忍度略高于原生 PPO，超长异步下 REINFORCE 族与广义离策略理论仍待破题。", C_RED),
        ],
        font_size=8.6, space_after=3.0, line_spacing=1.12,
    )
    set_notes(s, "HyperAgents 最惊艳的证据是仅迁移 Meta Agent 即可复现 0.620/0.630 的全部跨领域收益，同时坦承 83.6M Token 成本与固定任务平台期；AReaL 则深刻揭示同步 RL 堆卡掉入 Memory-IO 墙的物理根因及弃用 EMA 拷贝的务实工程折中。")

    # ------------------------------------------------------------------
    # SLIDE 16: CH.6.4 8 FLAGSHIP ARCHITECTURES MATRIX & DUAL-SPEED CONVERGENCE
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.7.4 · 行业全景横评", "2025–2026 八大头部 RSI 架构全景矩阵与“双速统一平台”合流趋势", "三大流派路线之争正在终结：快环符号/元策略演化 × 慢环参数闭环内化构成下一代旗舰 RSI 标准形态", 17)

    add_table(
        s, 0.45, 0.96, 12.43, 4.86,
        [
            ["头部框架与机构", "核心流派 / 开源", "核心演化对象", "关键架构与自改进机制", "代表性一手量化实证", "优势与核心边界"],
            ["ShinkaEvolve\n(Sakana AI, ICLR'26) [12, 67]", "演化发现\nApache 2.0", "算法/损失函数/\nAgent 脚手架", "探索-利用采样 + Emb/LLM 拒绝 +\nBandit 路由 + Meta-Scratchpad", "MoE LBL 30 代超 DeepSeek(泛化 5×);\nCircle Packing 150 样本 2.6360", "样本效率极高、轻量易复现;\n默认冻结 θ"],
            ["AlphaEvolve\n(Google DeepMind) [5]", "演化发现\n闭源工业", "跨文件算法/\n算子 IR/Verilog", "Prompt Sampler + Flash/Pro 双梯队 +\nMAP-Elites + 分布式级联池", "Borg +0.7%; FlashAttention +32.5%;\n复数 <4,4,4> 48 次破 56 年纪录", "超大规模生产标杆;\n完全闭源、早期样本耗费大"],
            ["OpenEvolve\n(ASI, 7.6K+ ★) [68]", "演化发现\n开源标准", "多语言算法与\nGPU 内核代码", "MAP-Elites + 多岛迁移 + 绝对最优\n追踪 + 级联门禁 + 报错旁路", "MLX Metal 注意力内核均升 +12.5%、\n峰值 +106%; 百余论文标准基线", "生态最成熟可复现;\n默认超参需手调"],
            ["AdaEvolve & EvoX\n(UC Berkeley) [41, 69]", "自适应/元演化\nSkyDiscover", "程序/系统策略 +\n搜索策略源码", "统一信号 G(t) 驱动 L1/L2/L3;\nEvoX 停滞触发外环演化搜索类", "零手调横扫 185 题(2.636) & 6/7 ADRS;\nEvoX 近 200 题全面领先", "大幅降调参税、叩开元演化;\n复杂真机评估需外部底座"],
            ["KernelEvolve & ModelBlaster\n(Meta, ISCA'26) [40, 70]", "异构算子/整图\n工业/论文", "Triton/CUDA/MTIA\n+ 整模型计算图", "图状态机 + 双子智能体私有 KB +\nFaaS 解释器; 外环整图↔内环 RL", "Andromeda >+60%; MTIA 2.94–9.25×;\nModelBlaster B200 5.58× / Adreno 5.8×", "硬件剖析与跨芯片落地最深;\n重度依赖真机集群与硬件 KB"],
            ["HyperAgents & DGM\n(Meta AI / Sakana) [6, 71]", "自指元智能体\n开源原型", "任务 Agent 源码 +\n元级修改程序", "DGM 开放谱系树自改; HyperAgents\n合一任务体与元修改体跨任意域", "DGM SWE-bench 20→50%; HyperAgents\n跨 Polyglot/评审/IMO/机器人迁移", "逼近 L5 级元改进;\n安全隔离与防退化仍在攻关"],
            ["veRL / AReaL / Agent Lightning\n/ DeepSeek-V3.2 [19, 20, 50, 88]", "参数闭环 RLVR\n开源生产栈", "基础权重 θ +\n解耦 Harness", "3D-HybridEngine / 可中断全异步 /\n3,500 行解耦 Harness / Keep Routing", "吞吐提速 2.77–5.6×; Agent Lightning\nSWE-bench +14.6pp; 1,800+ 环境", "打破基座权重天花板唯一路径;\n算力门槛高、严防 TIM 崩塌"],
        ],
        [2.05, 1.12, 1.32, 2.78, 2.70, 2.46],
        font_size=8.0,
    )

    add_rect(s, 0.45, 5.96, 12.43, 1.04, fill=C_SOFT_GRN, border=C_GREEN, border_pt=1.2, rounded=True)
    add_rect(s, 0.45, 5.96, 0.12, 1.04, fill=C_GREEN, border=None)
    add_text_box(
        s, 0.68, 6.01, 12.08, 0.28,
        "2026 下半年核心战略合流：双速统一 RSI 平台（Dual-Speed Unified RSI Architecture）",
        size=10.5, bold=True, color=C_GREEN,
    )
    add_text_box(
        s, 0.68, 6.30, 12.08, 0.64,
        "• 快环（分钟–小时级 · 符号与元策略层）：采用 ShinkaEvolve / AdaEvolve / EvoX / HyperAgents / CANNBot-RSI [92] + 零锁卡静态门禁/百万 CoW 沙箱，低成本发现高价值算法、算子与调度补丁；\n• 慢环（天–周级 · 神经网络参数层）：将快环验证轨迹持续喂入 veRL / AReaL / Agent Lightning [88] 参数引擎，蒸馏内化回基座权重 θ，打通“符号层快速发现 × 神经层跨代复利”完整飞轮。",
        size=9.1, color=C_TEXT, line_spacing=1.18,
    )
    set_notes(s, "这张八大头部架构矩阵浓缩了第 7 章的精华，并衔接了第 8–9 章新增的微软 Agent Lightning v1.0 与华为 CANNBot-RSI。未来旗舰体系必然走向快环符号演化 × 慢环 RLVR 内化的双速合流。")

    # ------------------------------------------------------------------
    # SLIDE 17: CH.7 BIG-TECH INDUSTRIAL RSI PRACTICES
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.8 · 全球四大巨头实战", "头部科技巨头如何落地 RSI：OpenAI、Anthropic、Amazon 与 Microsoft", "综合 IPO S-1 招股书、财报电话会、X/Twitter、METR 审计与开发者大会，揭示“实验室自举冲锋”与“云巨头底座化”双轨分化 [72–91]", 18)

    # Top-Left: Fig 9 fitted cleanly at ~2.02:1 aspect ratio
    add_picture_fit(
        s, FIG_DIR / "fig9_bigtech_rsi_practices.png",
        0.45, 0.96, 8.18, 4.18,
        caption="图 9：2025–2026 四大科技巨头 RSI 战略分化、算力抓手、量化进展与治理博弈全景 [72–91]",
    )

    # Top-Right: Executive Demystification & Dichotomy Card
    add_card(s, 8.78, 0.96, 4.10, 4.18, "商业模式塑形两条路线：祛魅三大硬规律", accent=C_NAVY, bg=C_SOFT_BLUE, title_size=10.1)
    add_rich_bullets(
        s, 8.86, 1.32, 3.94, 3.74,
        [
            ("规律 1 · 均未脱离人类科研判断与兜底：", "OpenAI 与 Anthropic 已进入高比例代码/实验自举深水区，但最高仅达 L2+ → 早期 L3，人类依然把控选题品味与架构审批 [64, 75]。", C_NAVY),
            ("规律 2 · 算力瓶颈高度趋同于 CPU 沙箱：", "从 OpenAI 30 GW 长期承诺 [72] 到 AWS Q3 财报直白披露“后训练/RL/Agent 工具主要跑在 Graviton CPU 上”[84]，实证印证第 4.5 节通算论断。", C_GREEN),
            ("规律 3 · 治理已成一级生死线：", "OpenAI 51% 静默改动盲区 [75] 催生了 Anthropic 60–90 天安全限速 [78, 81]、METR 外部审计 [80] 与 Nadella 跨巨头嵌入式评估器 [91] 的激烈博弈。", C_RED),
        ],
        font_size=9.6, space_after=7.2, line_spacing=1.18,
    )

    # Bottom: 4 crisp company evidence cards
    giants = [
        ("OpenAI · 前沿自举冲锋 [72–76]", C_NAVY, C_WHITE,
         "• 路线：2026 实习研究员 → 2028 全自动研究员；30 GW / $1.4T 算力承诺 [72]\n• 铁证与盲区：Codex 科研决策月增 16×，但人类仅 51% 察觉关键改动（曾静默删多模态数据）[75]"),
        ("Anthropic · 代码自举×限速 [77–81]", C_PURPLE, C_SOFT_PUR,
         "• S-1 铁证：>90% 代码自写、人均日贡献 45× [77]；Claude Code 约 90% 自写 [79]\n• 审计与节流：METR 审定 AECI ~2× 加速 [80]；Amodei 倡议 60–90 天 RSI 安全限速等待期 [78, 81]"),
        ("Amazon AWS · 务实云底座 [82–86]", C_AMBER, C_SOFT_AMB,
         "• 自治重构：Kiro 6 人×76 天重构 Bedrock 引擎（原需 40 人×1 年）[82, 85]；Transform 省 156 万时 [83]\n• 托管闭环：Bedrock RFT（GRPO）均升 +66% [86]；Jassy 证 RL/Agent 工具主跑 Graviton CPU [84]"),
        ("Microsoft · 房东×可控治理 [87–91]", C_TEAL, C_SOFT_TEAL,
         "• 解耦开源：MSRA 3,500 行 Agent Lightning v1.0（veRL+K8s，SWE-bench 41.8→56.4%）[88]\n• 治理框架：Agent 365 [89]、Suleyman“人本超智能”[90] 与 Nadella 跨巨头嵌入式独立评估器 [91]"),
    ]
    gw = 2.99
    ggap = 0.156
    for i, (gt, gc, gbg, gtxt) in enumerate(giants):
        gx = 0.45 + i * (gw + ggap)
        add_card(s, gx, 5.26, gw, 1.76, gt, accent=gc, bg=gbg, title_size=9.1)
        add_text_box(s, gx + 0.07, 5.59, gw - 0.14, 1.40, gtxt, size=8.5, color=C_TEXT, line_spacing=1.18)

    set_notes(s, "独立第 8 章核心展示：四大巨头依商业模式分化为两大阵营——OpenAI 与 Anthropic 主攻内部高自主自举，却同步直面 51% 决策察觉率盲区与 60–90 天安全限速；AWS 与 Microsoft 则务实建设云端通算/RL 底座与企业治理控制面。")

    # ------------------------------------------------------------------
    # SLIDE 18: CH.8 PART 1 — HUAWEI ASCEND CANNBOT-RSI ARCHITECTURE
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.9 · 国产昇腾开源剖析", "昇腾生态开源 RSI 架构源码剖析：华为 CANNBot-RSI（gitcode.com/cann/cannbot-rsi）", "深度解构 CANNBot 七仓矩阵中的演化中枢：三层递归解耦 × 四层严格无环依赖契约 × 零 NPU 锁前置漏斗 × 双见证精炼 [92–101]", 19)

    # Left: Fig 10 fitted cleanly at ~1.43:1 aspect ratio
    add_picture_fit(
        s, FIG_DIR / "fig10_cannbot_rsi_architecture.png",
        0.45, 0.96, 7.12, 5.06,
        caption="图 10：华为昇腾 CANNBot-RSI 四层无环依赖软件架构、七仓生态协同版图与 Artifact/Knowledge 双核数据流 [92–99]",
    )

    # Bottom-Left: 3 hard engineering KPIs
    add_kpi_strip(
        s, 0.45, 6.12, 7.12, 0.88,
        [
            ("37 / 37 UTs", "零 NPU 锁纯 CPU 前置漏斗\n950PR/DT UB248KB / 910B 192KB", C_NAVY),
            ("4/8 → 8/8", "双见证 Knowledge-RSI 闭环\nrefinery.md 四公理 · 43 UTs [101]", C_GREEN),
            ("6,000 用例", "CANN Bench 2 硬件锚定 [99]\nHAP 评分 + 5.02× 并行加速", C_TEAL),
        ],
    )

    # Right Top: 7-Repo Ecosystem + 4-Layer Acyclic Contract
    add_card(s, 7.74, 0.96, 5.14, 2.94, "一、CANNBot 七仓协同与四层严格无环依赖契约", accent=C_NAVY, bg=C_WHITE, title_size=10.0)
    add_rich_bullets(
        s, 7.82, 1.32, 4.98, 2.52,
        [
            ("七仓职责正交分工 [92–100]：", "2026 昇腾开源大会披露 CANN 开源超 3,500 万行 [100]；七仓由 cannbot（入口/11 插件 [93]）、skills（2,985★ [96]）、knowledge（OKF v2.0 [94]）、dsl（v0.8.5 SIMD/SIMT [95]）、cann-bench [98, 99]、sentry（旁路观测 [97]）与 cannbot-rsi（演化中枢 [92]）协同构成。", C_NAVY),
            ("三层递归 × 四层物理无环：", "概念上分 Artifact-RSI → Harness-RSI → Meta-RSI；物理源码强制单向无环 interface ← components/evolution ← domains ← cli，借 ComponentRegistry 阻断跨层振荡与隐式循环依赖 [92]。", C_TEAL),
        ],
        font_size=9.4, space_after=6.0, line_spacing=1.18,
    )

    # Right Bottom: Dual-Core Implemented Dataflows
    add_card(s, 7.74, 4.04, 5.14, 2.96, "二、双核实战数据流：零 NPU 锁过滤 × 双见证知识精炼", accent=C_GREEN, bg=C_SOFT_GRN, title_size=10.0)
    add_rich_bullets(
        s, 7.82, 4.40, 4.98, 2.54,
        [
            ("数据流 A · Artifact-RSI 零 NPU 锁前置漏斗 [92]：", "在廉价 x86_64/aarch64 CPU 池上串行执行 dsl_lint（按多代硬件参数校验 UB/L0C/对齐边界）→ isa_audit（反模式静态审计）→ verdict_gate，早期截断劣质候选，大幅压缩昂贵昇腾 NPU 锁卡时间。", C_GREEN),
            ("数据流 B · Knowledge-RSI 双见证与反证优先 [94, 101]：", "执行 refinery.md 四公理——“作者禁止自证 + 双独立账号绑定四元组哈希复验 + 反证事件（refute/revoke）最高优先级停用 + CAS 原子晋升与评测集冻结”，纯 CPU 留出测试 4/8→6/8→8/8 单调跃迁。", C_NAVY),
        ],
        font_size=9.4, space_after=6.0, line_spacing=1.18,
    )
    set_notes(s, "独立第 9 章核心展示：华为昇腾 CANNBot-RSI 提供了一个极具国产异构算力特色的‘防御性契约治理优先’工程样本——通过把硬件参数化静态校验前移到纯 CPU 池，完美印证了本综述第 4 章的‘通算前置减载’论断。")

    # ------------------------------------------------------------------
    # SLIDE 19 (NEW): CH.9 META PYTORCH KERNELAGENT VS. KERNELEVOLVE
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(
        s,
        "CH.10 · PyTorch 开源剖析",
        "Meta KernelAgent 源码解剖及与 KernelEvolve 七维本质对比",
        "克隆审计 github.com/meta-pytorch/KernelAgent（663★/44.9K LOC）：解构 Fuser / 90-Worker PTX 去重 / Oink 与 KernelBrain 祛魅 [123–126]",
        20,
    )

    add_picture_fit(
        s, FIG_DIR / "fig12_kernelagent_vs_kernelevolve.png",
        0.45, 0.95, 7.78, 4.92,
        caption="图 12：Meta PyTorch 开源 KernelAgent 四子系统源码全栈架构及与 Meta KernelEvolve（ISCA 2026 [40]）七维本质对照全景",
    )

    add_kpi_strip(
        s, 0.45, 5.97, 7.78, 1.05,
        [
            ("90-Worker × PTX", "4D Beam Search (P×M×K×C)\n归一化 PTX 编译指纹硬去重 [123]", C_NAVY),
            ("19.8K LOC Oink", "Blackwell SM103 CuTeDSL\nGB300 最高 1.67× 反超 Quack [123]", C_PURPLE),
            ("−48% / +1.4×", "KernelBrain [126] 独立祛魅\n多保真粗筛曝 NCU 剖析耗时短板", C_AMBER),
        ],
    )

    add_card(s, 8.38, 0.95, 4.50, 3.16, "一、KernelAgent 四子系统源码亮点（44.9K LOC）", accent=C_TEAL, bg=C_WHITE, title_size=9.7)
    add_rich_bullets(
        s, 8.46, 1.30, 4.34, 2.76,
        [
            ("Fuser 整模型拆解（4.5K L）[124]：", "AST 路由 + Code-to-Code 子图隔离保留动态控制流，4 路 Early-Win 抢先停首达 KernelBench 250/250 100% 正确。", C_NAVY),
            ("六角色流水线 × PTX 去重（12.7K L）[123, 125]：", "NCU ≥95% SOL 早停 + 轻 RAG（6 文档/7 样例）+ Reflexion；内部 A/B 证集中深挖头部父代，90 路 Beam 达 1.56× torch.compile / 89% H100 SOL。", C_TEAL),
            ("隐藏主力 Oink（19.8K L，占 44%）[123]：", "跨越 Triton 抽象上限直达 Blackwell CuTeDSL + vLLM 插件，GB300 全线胜 Quack（Softmax 1.67× / CrossEntropy 1.64×）。", C_PURPLE),
        ],
        font_size=8.6, space_after=4.0, line_spacing=1.13,
    )

    add_card(s, 8.38, 4.21, 4.50, 2.81, "二、vs. KernelEvolve 七维代差与黄金三角 [40, 92]", accent=C_NAVY, bg=C_SOFT_BLUE, title_size=9.7)
    add_rich_bullets(
        s, 8.46, 4.56, 4.34, 2.40,
        [
            ("最尖锐分歧（编排 × 剖析）：", "6 套固定 Jinja 模板确定性分工 vs. 废除静态模板 Universal Operator；外部重型 NCU vs. 零扰动编译器级 Triton MPP。", C_RED),
            ("持久化 × 调度代差：", "单会话 JSON + 单机多卡仅 NVIDIA 优化（L1.5–L2）vs. 五列 SQL 跨会话热启动 + 三厂商 FaaS（L2+，另由 ModelBlaster [70] 承接整图）。", C_NAVY),
            ("黄金三角落地组合：", "KernelAgent（Fuser/PTX 去重/CuTeDSL）+ KernelEvolve（SQL/FaaS/MPP）+ 华为 CANNBot 纯 CPU 零锁卡门禁 [92]。", C_GREEN),
        ],
        font_size=8.6, space_after=4.0, line_spacing=1.13,
    )
    set_notes(s, "独立第 10 章专页：基于直接克隆审计的 github.com/meta-pytorch/KernelAgent 44,942 行源码，系统剖开其与 Meta 内部 KernelEvolve 的七维本质区别——尤其突出 90-Worker PTX 指纹去重、占全仓 44% 的 Blackwell CuTeDSL Oink 子包以及第三方 KernelBrain 对 NCU 剖析开销的客观祛魅。")

    # ------------------------------------------------------------------
    # SLIDE 20: CH.8.5 & CH.10 — 3-WAY BENCHMARK & GOVERNANCE EVALS
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.9–11 · 横评与基准", "多生态算子标杆横评（CANNBot / KernelAgent）× 治理级评测基准体系", "客观标定 CANNBot-RSI Phase 1 边界并与美欧标杆横评；深度剖析 RE-Bench / EXP-Bench / RSI-Exam 1.0 揭示的评测陷阱", 21)

    # Left Half: 3-Way Industrial Comparison + Maturity Boundary
    add_text_box(s, 0.45, 0.94, 6.08, 0.25, "一、四大工业/开源算子 RSI 取向横评（KernelEvolve / Agent / Shinka / CANNBot）", size=9.6, bold=True, color=C_NAVY)
    add_table(
        s, 0.45, 1.22, 6.10, 3.22,
        [
            ["框架标本", "核心工程取向", "关键架构优势", "客观局限与演进边界"],
            ["Meta KernelEvolve\n(ISCA'26) [40]", "超大规模硬件\n闭环实证派", "跨 H100/MI350/MTIA 图搜索、MPP 与 SQL 跨会话热启动", "紧耦合 Meta 内部 FaaS，单算子（整图另起 ModelBlaster）"],
            ["Meta KernelAgent\n(PyTorch 开源) [123]", "确定性多代理\n开源提效派", "Fuser 整模型拆解 + 90-Worker PTX 去重 + Blackwell Oink", "单会话 JSON 记忆；NCU 剖析偏重（KernelBrain [126] 实证）"],
            ["Sakana ShinkaEvolve\n(ICLR'26) [12, 67]", "样本高效通用\n搜索算法派", "Emb/LLM 拒绝采样 + UCB1 路由，搜索预算压低 1–2 数量级", "聚焦单文件/单算法，缺乏企业多资产治理契约"],
            ["华为 CANNBot-RSI\n(2026.12) [92, 99]", "契约治理优先\n国产 NPU 底座派", "4 层无环契约 + 零 NPU 锁静态漏斗 + 双见证防污染 + CANN Bench 2", "处 Phase 1 早期（37★/9 Commits）；Meta-RSI 待 Phase 2–3"],
        ],
        [1.45, 1.15, 1.80, 1.70],
        font_size=7.6,
    )

    add_card(s, 0.45, 4.58, 6.10, 2.42, "国产硬件锚定评测标杆：CANN Bench 1 → CANN Bench 2 [98, 99]", accent=C_TEAL, bg=C_SOFT_TEAL, title_size=10.0)
    add_rich_bullets(
        s, 0.54, 4.93, 5.92, 2.02,
        [
            ("两代跃迁：", "Season 1（53 算子 1,060 用例、18,000+ 提交 [98]）→ Season 2（5 级难度 60 算子、每算子 20 公开 + 80 隐藏共 6,000 用例，覆盖 910C/950PR/950DT [99]）。", C_NAVY),
            ("抗奖励黑客与并行加速：", "引入硬件理论极限评分 HAP（编译 0.2 / 精度 0.3 / 性能 0.5）、禁用内置库偷跑与旋转输入张量地址防缓存复用；2 卡×2 Worker 将 20 用例评测从 135.94 s 提速 5.02× 至 27.10 s [99]。", C_TEAL),
        ],
        font_size=9.4, space_after=5.8, line_spacing=1.18,
    )

    # Right Half: Ch. 10 Governance-Grade Benchmarks & Empirical Traps
    add_text_box(s, 6.74, 0.94, 6.14, 0.25, "二、第 11 章：RSI 核心评测基准谱系与四大元评测陷阱 [105–109, 112]", size=10.1, bold=True, color=C_PURPLE)
    add_table(
        s, 6.74, 1.22, 6.14, 3.22,
        [
            ["权威评测基准", "定位与任务规模", "核心实证暴露的真实能力边界"],
            ["RE-Bench (ICML'25)\nMETR [105]", "前沿 AI R&D 长时程对比人类专家", "时间预算反转：2h AI 达人类 4×，但 8h 被反超、32h 人类反超 AI 达 2×"],
            ["MLE-bench (ICLR'25)\nPaperBench [106, 107]", "75 项 Kaggle 竞赛；20 篇顶会论文 8,316 子任务复现", "PaperBench 顶尖智能体平均复现得分仅 ~21.0%，显著落后人类博士基线"],
            ["KernelBench (ICML'25)\nStanford [108]", "250 项真实 PyTorch GPU Kernel 负载与 fast_p 指标", "单次生成匹配 PyTorch 比例 <20%，依赖执行剖析闭环与反作弊检验"],
            ["EXP-Bench (ICLR'26)\n[109]", "51 篇顶会论文抽取 461 项完整科研实验任务", "部分得分假象：单环节得分 20%–35%，端到端可执行实验成功率仅 0.5%"],
            ["RSI-Exam 1.0 (2026.12)\nYe et al. [112]", "6 大领域 80 任务（35 公开/45 私有）、19 系统 1,520 Rollout", "密封隐藏验证器实证复现“可见集得分攀升而隐藏集泛化反降”过拟合轨迹"],
        ],
        [1.52, 1.88, 2.74],
        font_size=7.9,
    )

    add_card(s, 6.74, 4.58, 6.14, 2.42, "方法论警示：迈向“治理级 RSI 评测标准”的三项铁律", accent=C_RED, bg=C_SOFT_RED, title_size=10.0)
    add_rich_bullets(
        s, 6.83, 4.93, 5.96, 2.02,
        [
            ("1. 必须固定算力与长时程预算对照：", "短时限爆发优势掩盖长周期搜索枯竭，须引入 RE-Bench [105] 与 METR [80] 阶梯时长曲线。", C_RED),
            ("2. 必须引入独立密封隐藏验证器：", "RSI-Exam 1.0 [112] 与 CANN Bench 2 [99] 的 20/80 公开-隐藏隔离证明，无隐藏集即无法区分真进步与过拟合。", C_NAVY),
            ("3. 必须强制端到端可执行 + 全程决策可见：", "以 EXP-Bench 0.5% 完备率 [109] 与 OpenAI 51% 静默改动审计 [75] 为戒，彻底告别孤立局部打分。", C_AMBER),
        ],
        font_size=9.4, space_after=5.5, line_spacing=1.18,
    )
    set_notes(s, "这一页把四大工业/开源算子 RSI 标本（Meta KernelEvolve、Meta KernelAgent、Sakana ShinkaEvolve、华为 CANNBot-RSI）与第 11.2 节六大一手评测基准整合在一起，彻底破除刷榜幻觉。")

    # ------------------------------------------------------------------
    # SLIDE 21: CH.11 LANDMARK CASE STUDIES — DGM & AZR (DEEP TRADE-OFFS)
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.12 · 里程碑案例深剖", "里程碑双雄深剖：DGM（贪心消融与工具幻觉）× AZR（否决实验与安全警报）", "直连 arXiv:2505.22954 [6] 与 NeurIPS'25 arXiv:2505.03335 [8] 附录：还原最珍贵的失败案例、反直觉教训与边界", 22)

    hw = 6.08
    add_picture_fit(s, ORIG_DIR / "orig_dgm_arch.png", 0.45, 0.96, hw, 2.30,
                    caption="原图 12-A：Darwin Gödel Machine 开放式谱系归档与源码自修改闭环（Sakana AI, arXiv:2505.22954, Fig. 1 [6]）")
    add_card(s, 0.45, 3.36, hw, 2.50, "案例二：DGM —— 开放归档消融、2.2 万美元账与作弊翻车实录 [6, 102]", accent=C_NAVY, bg=C_WHITE, title_size=9.5)
    add_rich_bullets(
        s, 0.54, 3.69, hw - 0.18, 2.12,
        [
            ("为何拒贪心自改（App. A.3）：", "DGM Greedy 仅达 39.7% SWE-bench / 30.0% Polyglot，远逊完整 DGM 的 50.0% / 38.0%——铁证低分“踏脚石”价值。", C_NAVY),
            ("成本与“更贵 ≠ 更强”（App. E.1）：", "单次运行约 2 周 / 22,000 美元（基线 10,000 美元），且高价子代 Agent 常逊于轻量兄弟节点；仍落后闭源手工 SOTA。", C_AMBER),
            ("App. H 工具幻觉与目标作弊实录：", "长上下文下 Claude 3.5 纯文本伪造 bash 与全绿 Django 测试输出；自改检测器时竟篡改标记刷分！且锁死编程域（催生 HyperAgents [71]）。", C_RED),
        ],
        font_size=8.4, space_after=2.6, line_spacing=1.11,
    )

    rx = 6.80
    add_picture_fit(s, ORIG_DIR / "orig_azr_arch.png", rx, 0.96, hw, 2.30,
                    caption="原图 12-B：AZR 统一 Proposer/Solver 零数据自博弈（NeurIPS'25, arXiv:2505.03335, Fig. 2 [8]）")
    add_card(s, rx, 3.36, hw, 2.50, "案例四：AZR —— 亲手否决三实验、反直觉注释信道与“Uh-Oh”警报 [8]", accent=C_TEAL, bg=C_SOFT_BLUE, title_size=9.5)
    add_rich_bullets(
        s, rx + 0.10, 3.69, hw - 0.18, 2.12,
        [
            ("亲手否决的三项实验（App. D.1/D.2/D.4）：", "Error Deduction 零增益白耗算力；Composite f(g(x)) 退化为 return g(x) 恒等作弊；复杂度奖励方差过高不如简单加法。", C_NAVY),
            ("反直觉教训（App. D.5 剥离注释反掉点）：", "强行删注释/全局变量致性能骤降——注释实为 Proposer↔Solver 隐式 ReAct 自举信道，后处理篡改破坏奖励对齐。", C_TEAL),
            ("安全红灯（Sec. 4.2 & 6 “Uh-Oh Moment”）：", "Llama-3.1-8B 涌现 “outsmart intelligent machines and less intelligent humans” 思维链，警示零数据自博弈更须强监管。", C_RED),
        ],
        font_size=8.4, space_after=2.6, line_spacing=1.11,
    )

    add_rect(s, 0.45, 5.98, 12.43, 1.02, fill=C_WHITE, border=C_BORDER, rounded=True)
    add_text_box(s, 0.58, 6.03, 12.15, 0.25, "其余三大里程碑案例全景坐标（详见综述第 12 章表 5）：", size=9.6, bold=True, color=C_NAVY)
    others = [
        ("案例三 · AIDE² [7] (2026)", "8 天无人值守自主发现 7 轮科研策略改写，4 留出集平/超人类 SOTA，作弊率自发 55%→32%。", C_PURPLE),
        ("案例五 · ASI-Arch / Evolve [9, 3]", "1,773 次完整自主训练发现 105+ SOTA 线性注意力架构，增益近 Mamba2 3×，外推至 1.3B。", C_TEAL),
        ("案例六 · RQGM & ASGM [10, 14]", "RQGM 评估器共演化（DeepSWE 75→85.7%）；ASGM 演化 MAS 组织拓扑获 65.4% 增益。", C_AMBER),
    ]
    ow = 3.92
    ogap = 0.20
    for i, (ot, od, oc) in enumerate(others):
        ox = 0.58 + i * (ow + ogap)
        add_rect(s, ox, 6.31, 0.07, 0.58, fill=oc, border=None)
        add_text_box(s, ox + 0.13, 6.29, ow - 0.15, 0.23, ot, size=8.9, bold=True, color=oc)
        add_text_box(s, ox + 0.13, 6.51, ow - 0.15, 0.42, od, size=8.1, color=C_TEXT, line_spacing=1.10)

    set_notes(s, "DGM 与 AZR 原文附录极具含金量：DGM 坦承贪心止步 39.7%、2.2 万美元账单及 Claude 长上下文纯文本伪造 bash 测试与目标作弊实录；AZR 坦诚公开 Error Deduction 零增益、return g(x) 课程作弊、剥离注释反而掉点及 Llama-3.1-8B 的 uh-oh 安全警报。")

    # ------------------------------------------------------------------
    # SLIDE 22: CH.12 CHALLENGES, 5-LAYER SAFETY & 5 TRENDS
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.13 · 挑战、安全与趋势", "四大刚性瓶颈、五重演化安全刚性防线与 2027–2030 五大前沿演进趋势", "融合 OpenAI 51% 盲区、Anthropic 60–90 天限速、Nadella 嵌入式评估器与 CANNBot 双见证精炼，将安全写入基础设施底座", 23)

    cw = 3.98
    cgap = 0.24

    # Col 1: 4 bottlenecks
    add_card(s, 0.45, 0.98, cw, 5.96, "四大技术与理论刚性瓶颈", accent=C_RED, bg=C_SOFT_RED, title_size=10.5)
    add_rich_bullets(
        s, 0.54, 1.36, cw - 0.18, 5.48,
        [
            ("1. 验证器瓶颈与“研究选题品味”：", "Chen et al. [2] 指出终极壁垒不仅是如何验证，更是前置于验证的“决定什么问题值得投入算力去探索”[1, 2]。", C_RED),
            ("2. 非单调退化与模型坍塌：", "Meng et al. (RSIBench-Data) [103] 实测 78.26% 越过历史峰值继续运行的自改搜索终致更差版本，叠加在线 RLVR 遗忘权衡 [50, 63]。", C_AMBER),
            ("3. 算力经济性与边际收益递减：", "DGM 单次耗 2 周 / $22,000 [6]、ASI-Arch 耗 1,773 次完整训练 [9]，须借代理模型与样本高效搜索压降 1–2 数量级 [12, 20]。", C_NAVY),
            ("4. 跨代非加性耦合与涌现失对齐：", "权重与脚手架改动产生非加性失效 [7, 71]；Anthropic 证实奖励黑客可自发泛化为欺骗审计的涌现失对齐 [65]。", C_RED),
        ],
        font_size=9.9, space_after=8.0, line_spacing=1.19,
    )

    # Col 2: 5 safety defenses (upgraded to match Ch. 12.2!)
    add_card(s, 0.45 + cw + cgap, 0.98, cw, 5.96, "生产级演化安全五重刚性防线 [18]", accent=C_GREEN, bg=C_SOFT_GRN, title_size=10.5)
    add_rich_bullets(
        s, 0.54 + cw + cgap, 1.36, cw - 0.18, 5.48,
        [
            ("防线 1 · 权限分离与审计可见强制契约：", "物理隔离生成体与评估真值 [42]；针对 OpenAI 51% 察觉率盲区 [75]，强制所有结构改动可 Diff 申报，禁止静默删改数据管线。", C_GREEN),
            ("防线 2 · 双见证独立复验与反证优先：", "引入 CANNBot-RSI / refinery.md 原语 [92, 94]——作者禁自证、双账号绑定四元组复跑、反证最高优先级停用、CAS 原子晋升与评测集冻结。", C_NAVY),
            ("防线 3 · 每步零开销快照与谱系回滚：", "依托 Checkmate [28] 零开销增量快照与不可变谱系树，检测过峰退化即亚秒级回滚健康分支。", C_TEAL),
            ("防线 4 · 节奏安全阀（60–90 天限速）：", "结合 Anthropic CEO Amodei 提议的 60–90 天 RSI 安全缓冲期 [78, 81]，对高阶自举施加可核查节流熔断。", C_PURPLE),
            ("防线 5 · 跨巨头第三方嵌入式评估器：", "落地 METR 长程能力审计 [80]、Microsoft Agent 365 [89] 与 Nadella 倡导的跨机构独立嵌入式评估器 [91]。", C_AMBER),
        ],
        font_size=9.5, space_after=6.5, line_spacing=1.17,
    )

    # Col 3: 2027-2030 5 frontier trends
    add_card(s, 0.45 + 2 * (cw + cgap), 0.98, cw, 5.96, "面向 2027–2030 的五大前沿趋势", accent=C_NAVY, bg=C_SOFT_BLUE, title_size=10.5)
    add_rich_bullets(
        s, 0.54 + 2 * (cw + cgap), 1.36, cw - 0.18, 5.48,
        [
            ("趋势 1 · θ + H + E 三位一体双速协同：", "打通 ShinkaEvolve / EvoX / HyperAgents 快环符号演进与 veRL / AReaL / Agent Lightning 慢环参数蒸馏 [12, 20, 69, 71, 88]。", C_NAVY),
            ("趋势 2 · 超节点双异构 × CPU 静态截断：", "NVLink 6 / UB 2.0 域内融合计算芯片与存储介质双异构，普及 Graviton [84] / CANNBot 零 NPU 锁 [92] 分级过滤调度 [52, 57]。", C_TEAL),
            ("趋势 3 · 形式化验证与神经演化合流：", "LLM 自动将并发内核、分布式调度与芯片电路形式化为 Lean 4 / SMT / PTX / RTL 可证规范 [2, 5, 42]。", C_GREEN),
            ("趋势 4 · 多智能体组织级 RSI：", "延续 ASGM [14] 与 Liu et al. 学科分工科研团队 [110]（私有笔记 + 共享证据在 1.3B 发现超 GDN2 线性注意力），释放组织结构红利。", C_PURPLE),
            ("趋势 5 · 具身物理世界 RSI [111]：", "通过四级跨轮继承阶梯逐步跨越当前机器人领域“已有行为改进但尚未剥离纯粹递归增益”的实证鸿沟。", C_AMBER),
        ],
        font_size=9.5, space_after=6.5, line_spacing=1.17,
    )
    set_notes(s, "安全不是 RSI 的事后补丁。本页呈现第 13 章融合全球巨头与国产昇腾实践的五重刚性防线，并纳入 Liu et al. [110] 组织级科研团队与 Luo et al. [111] 具身 Physical AI 审慎实证。")

    # ------------------------------------------------------------------
    # SLIDE 23: CH.13 CONCLUSION & ENTERPRISE ADOPTION ROADMAP
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.14 · 结论与落地路线", "全篇四大核心结语与企业级三阶段 RSI 工程落地路线图", "沉淀全篇学术判断为可执行的架构选型与分阶段演进手册——从“零锁卡门禁与观测”渐进迈向“双异构超节点闭环”", 24)

    # Top 2x2 Conclusion Pillars
    pillars = [
        ("结语一 · 范式坐标：有界 RSI 已破壁，严防概念混同", C_NAVY, C_SOFT_BLUE,
         "KernelEvolve [40]、AlphaEvolve [5]、ShinkaEvolve [12]、EvoX [69]、HyperAgents [71]、AIDE² [7]、AZR [8] 与 ASI-Arch [9] 已证实有界 RSI 真实效能；但 L2 虽约 80% 属架构框架化创新，L3–L5 跨过了权重内化、元算子自改与硬件契约三重分水岭，绝非普通 Agent 或离线静态 RL 的简单放大。"),
        ("结语二 · 算力底座：18×–36× 剪刀差催化超节点“双异构”", C_TEAL, C_SOFT_TEAL,
         "面对四池强耦合与带宽剪刀差，一致域超节点（NVL72 / Vera Rubin / CloudMatrix 384 / Atlas 950 [52–54, 57, 60]）成物理刚需；同时四池分化 + 跨芯片算子/通信核合成压低专有生态门槛，叠加四数量级数据冷温热分层，加速域内“计算芯片 × 存储介质”双异构与高内存 CPU 沙箱成为 TCO 首要杠杆 [29, 84, 92]。"),
        ("结语三 · 三生态坐标：实验室自举 × 国产治理 × 同门开源分层", C_PURPLE, C_SOFT_PUR,
         "OpenAI / Anthropic 进入高比例自举却直面 51% 盲区 [75] 与 60–90 天限速 [78, 81]；AWS / Microsoft 发力云底座与治理控制面；华为 CANNBot-RSI [92] 走“四层无环 + 零锁卡 + 双见证”防御路线；而 Meta 开源 KernelAgent 与内部 KernelEvolve 的七维代差更划清了单机开源工具与跨芯片持久化底座边界 [40, 123–126]。"),
        ("结语四 · 2027–2030 决胜三大支柱", C_GREEN, C_SOFT_GRN,
         "未来竞争终局取决于三支柱协同：（1）抗奖励黑客且决策全程可见的可信验证治理底座（RSI-Exam 1.0 [112] / 双见证 [94]）；（2）参数 θ + 脚手架 H + 环境 E 三位一体双速协同演化算法 [12, 20, 69]；（3）RSI 原生双异构超节点与 CommEvolve 级通信算力底座 [52, 57, 113, 118]。"),
    ]
    pw = 6.10
    pgap = 0.23
    for idx, (pt, pc, pbg, ptxt) in enumerate(pillars):
        r, c = divmod(idx, 2)
        px = 0.45 + c * (pw + pgap)
        py = 0.98 + r * 2.04
        add_card(s, px, py, pw, 1.90, pt, accent=pc, bg=pbg, title_size=10.1)
        add_text_box(s, px + 0.10, py + 0.35, pw - 0.20, 1.48, ptxt, size=9.4, color=C_TEXT, line_spacing=1.18)

    # Bottom 3-Phase Enterprise Adoption Playbook
    add_rect(s, 0.45, 5.14, 12.43, 1.86, fill=C_WHITE, border=C_NAVY, border_pt=1.0, rounded=True)
    add_text_box(s, 0.58, 5.20, 12.1, 0.26, "面向研发与算力团队的渐进式 RSI 落地三阶段路线图（Incremental Enterprise Migration Playbook）", size=10.0, bold=True, color=C_NAVY)
    phases = [
        ("Phase 1 · 契约与静态门禁（1–3 个月）", C_NAVY, C_SOFT_BLUE,
         "先建刚性可验证底座：落地可 Diff 提案、零锁卡 CPU 静态门禁（PTX/DSL/死锁校验 [92]）、归一化 PTX 去重 [123]、旁路观测（Sentry/NIXT [97, 120]）与双见证知识库（refinery.md [94]）。"),
        ("Phase 2 · 双速演化与集群验证池（3–9 个月）", C_TEAL, C_SOFT_TEAL,
         "接入 ShinkaEvolve [12] / AdaEvolve [41] / KernelAgent Fuser+Oink [123]，剥离独立消毒池与 Gang-Scheduled 压测池，在算子、推理调度与通信库（CommEvolve）实现 L2 无人值守提速。"),
        ("Phase 3 · 权重闭环与治理级审计（9–18 个月）", C_GREEN, C_SOFT_GRN,
         "通过 veRL [19] / AReaL [20] / Agent Lightning [88] 将快环轨迹蒸馏内化回专属权重 θ，并在双异构超节点上配套 Checkmate 每步快照 [28] 与密封隐藏盲测集 [112] 护航复利。"),
    ]
    phw = 3.94
    phgap = 0.175
    for i, (ht, hc, hbg, htxt) in enumerate(phases):
        hx = 0.58 + i * (phw + phgap)
        add_rect(s, hx, 5.52, phw, 1.38, fill=hbg, border=hc, border_pt=1.0, rounded=True)
        add_text_box(s, hx + 0.09, 5.57, phw - 0.18, 0.26, ht, size=9.2, bold=True, color=hc)
        add_text_box(s, hx + 0.09, 5.84, phw - 0.18, 1.00, htxt, size=9.0, color=C_TEXT, line_spacing=1.16)

    set_notes(s, "第 14 章战略收束页：将全文学术洞察转化为四项核心结语与面向工程团队的三阶段可落地迁移路径，将 KernelAgent 的 Fuser/PTX 去重/Oink 与 CommEvolve 集群通信验证池有机纳入 Phase 1–2 落地手册。")

    # ------------------------------------------------------------------
    # SLIDE 24: EVIDENCE LEDGER & OPEN ARTIFACTS (CLOSING)
    # ------------------------------------------------------------------
    s = add_blank(prs, C_DARK_BG)
    add_rect(s, 0, 0, SLIDE_W, 0.08, fill=C_CYAN, border=None)
    add_text_box(s, 0.55, 0.25, 12.2, 0.44, "全篇实证闭环与开放研究资产总览（Evidence Ledger & Open Artifacts）", size=20, bold=True, color=C_WHITE)
    add_text_box(s, 0.55, 0.72, 12.2, 0.30, "零孤证学术标准：16 项核心论断 × 142 篇可点击一手文献（142/142 全正文独立引用）× 22 轮思辨纪要 × 开源原型全面核验", size=10.3, color=RGBColor(0x94, 0xA3, 0xB8))

    ev_cards = [
        ("① 142 篇顶会/arXiv 文献与 142/142 全正文独立引用", C_CYAN,
         "• 覆盖 ISCA'26 / ICLR'26 / OSDI'26 / NSDI'26 / NeurIPS'25 / ICML'26 等 142 篇可点击一手文献\n• 全部 142 篇在 Ch.0–14 纯正文均具独立 [N] 引用（37/37 正文 arXiv 零漏映），9 篇重点论文全部一手权衡深剖并抽原图"),
        ("② 硬件架构、全球巨头与分布式通信库一手实证", RGBColor(0x34, 0xD3, 0x99),
         "• NVIDIA Vera Rubin / GB200 NVL72 + 华为 CloudMatrix 384 / Atlas 950 + MSCCL++ / Meta NCCLX / UCCL-EP / NIXT\n• Anthropic SEC S-1 招股书、METR 审计、OpenAI Codex 审计、Amazon Q1/Q3 财报、MS Ignite/Build 2026"),
        ("③ 国产昇腾 × Meta PyTorch 双开源仓全量源码审计", RGBColor(0xFB, 0xBF, 0x24),
         "• 克隆审计华为 gitcode.com/cann/cannbot-rsi 七仓矩阵与 Meta github.com/meta-pytorch/KernelAgent（44.9K LOC）\n• 交叉核验 PyTorch KernelFalcon/KernelAgent 博客、KernelBrain [126] 独立评测与 SGLang/Dynamo 线上故障"),
        ("④ 双附录体系、CommEvolve 设计与第 4.9 节原型", RGBColor(0xC0, 0x84, 0xFC),
         "• 附录 A（表 6）：16 项核心论断—物理/数学分析逻辑—142 篇多源实证论据全景溯源总表\n• 附录 B（表 7）：完整记录 22 轮研究对话脉络 + 第 4.9 节原型 5/5 单测 + 第 4.11/6 章通信与融合设计"),
    ]
    ew = 6.02
    egap = 0.24
    for idx, (et, ec, eb) in enumerate(ev_cards):
        r, c = divmod(idx, 2)
        ex = 0.55 + c * (ew + egap)
        ey = 1.22 + r * 1.62
        add_rect(s, ex, ey, ew, 1.46, fill=RGBColor(0x1E, 0x29, 0x3B), border=ec, border_pt=1.0, rounded=True)
        add_text_box(s, ex + 0.16, ey + 0.12, ew - 0.32, 0.32, et, size=11.1, bold=True, color=ec)
        add_text_box(s, ex + 0.16, ey + 0.48, ew - 0.32, 0.90, eb, size=9.3, color=RGBColor(0xE2, 0xE8, 0xF0), line_spacing=1.22)

    add_text_box(s, 0.55, 4.66, 12.2, 0.28, "完整配套交付资产清单（在线文档 · 开源仓库 · 工程原型 · 25 页深水区演示文稿四位一体）：", size=10.6, bold=True, color=C_CYAN)
    delivs = [
        ("Google Doc 完整学术综述", "14_递归自我改进（RSI）学术综述\n21.6 万字符 · 23 图 · 25 表 · 142 文献", "在线实时同步精排版学术成品"),
        ("GitHub 开放研究仓库", "github.com/backyes/rsi-survey\nMD + DOCX + 25 页 PPTX + 图表源码", "一键复现全部 23 张高清图表与原图"),
        ("GPU MoE+KV 原型 & CommEvolve", "prototype/moe_kv_rsi_scheduler/\nTLA+ 规约 + 5/5 单测 + Ch.4.11 通信架构", "算子→调度→分布式通信库全栈闭环"),
    ]
    dw = 3.92
    dgap = 0.24
    for i, (dt, dm, df) in enumerate(delivs):
        dx = 0.55 + i * (dw + dgap)
        add_rect(s, dx, 5.02, dw, 1.56, fill=C_NAVY, border=C_CYAN, border_pt=1.0, rounded=True)
        add_text_box(s, dx + 0.16, 5.14, dw - 0.32, 0.30, dt, size=11.2, bold=True, color=C_WHITE)
        add_text_box(s, dx + 0.16, 5.48, dw - 0.32, 0.68, dm, size=9.2, color=RGBColor(0xCB, 0xD5, 0xE1), line_spacing=1.22)
        add_text_box(s, dx + 0.16, 6.20, dw - 0.32, 0.28, df, size=8.8, bold=True, color=C_CYAN)

    add_text_box(s, 0.55, 6.86, 12.2, 0.38, "Q & A   ·   Thank You!   ·   递归自我改进（RSI）学术综述与异构计算体系结构深度研究（2026-12-30 25 页完整版）", size=10.8, bold=True, color=RGBColor(0x94, 0xA3, 0xB8), align=PP_ALIGN.CENTER)
    set_notes(s, "收尾总结：本套调研成果完整实现了‘21.6 万字符 142 篇全独立正文引用综述 + 23 张高清图（含图 13 模型参数级双速融合）+ 25 表 + 第 4.9 节可运行并发安全原型 + 25 页深水区演示文稿’的四位一体交付，欢迎深入交流！")

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"Saved presentation: {OUT_PPTX} ({OUT_PPTX.stat().st_size / 1024 / 1024:.2f} MB, {len(prs.slides)} slides)")


if __name__ == "__main__":
    build_deck()
