#!/usr/bin/env python3
"""Export live Google Docs API dump-body JSON to GitHub-Flavored Markdown & native OOXML DOCX.

Reads lossless `gdocs readonly dump-body` JSON directly (bypassing Google Drive API's 10 MB
files.export cap) and writes:
  1. survey/RSI_Academic_Survey_2026.md
  2. survey/14_RSI_Academic_Survey_2026.docx  (pure-Python OOXML with styles, hyperlinks,
     styled tables, callout shading, and all 22 high-DPI embedded figures)
"""

from __future__ import annotations

import json
import pathlib
import re
import sys
import zipfile
from xml.sax.saxutils import escape as xesc

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
SURVEY_DIR = ROOT / "survey"

FIGURES_IN_ORDER = [
    ("图 0：真实生产级 RSI 框架全景解剖——Meta KernelEvolve（ISCA 2026）软件架构、六步计算流与算子加速实证", "figures/fig0_kernelevolve_anatomy.png"),
    ("原图 0-A：Meta KernelEvolve（ISCA 2026, arXiv:2512.23236, Fig. 1）原始全栈系统架构图", "figures/originals/orig_kernelevolve_arch.png"),
    ("图 1：递归自我改进（RSI）双层嵌套闭环机制、验证信号强度层级与五级自主性演进图谱", "figures/fig1_rsi_architecture.png"),
    ("图 2：Coding Agent 与 RSI 计算系统架构对比", "figures/fig2_system_comparison.png"),
    ("图 3：Coding Agent 与 RSI 的六维计算系统负载画像对比及主流超节点架构能力映射", "figures/fig3_supernode_profile.png"),
    ("图 4：从传统大模型训练、传统推理到 RSI 闭环演化的计算范式跃迁及六大核心计算系统研究版图", "figures/fig4_paradigm_shift.png"),
    ("图 5：基于 ShinkaEvolve / AlphaEvolve 优化分布式 MoE 推理系统的软件架构、三级漏斗数据流、四层存储栈及核心瓶颈视图", "figures/fig5_shinkaevolve_inference_rsi.png"),
    ("图 6：GPU MoE + KV Cache 混合流量调度系统研发对比：Hermes 交互式 Agent vs. RSI 改造架构", "figures/fig6_hermes_vs_rsi_moe_kv.png"),
    ("图 11：从单卡单算子 KernelEvolve 演进至分布式通信库优化分析系统（CommEvolve）全栈架构", "figures/fig11_commevolve_architecture.png"),
    ("图 7：传统强化学习后训练（RLHF / 静态 RLVR）vs. 递归自我改进（RSI）——范式与系统压力代差", "figures/fig7_rl_posttrain_vs_rsi.png"),
    ("图 13：模型参数视角下的等价性辨析与未来融合架构——强化后训练微调 × 参数更新型 RSI", "figures/fig13_param_rsi_posttrain_convergence.png"),
    ("图 8：ShinkaEvolve（ICLR 2026）深度架构解剖与 2025–2026 行业三大流派头部 RSI 架构全景图谱", "figures/fig8_flagship_rsi_architectures.png"),
    ("原图 7-A：Sakana AI ShinkaEvolve（ICLR 2026, arXiv:2509.19349, Fig. 1）原始六模块演化闭环与 Circle Packing 样本效率横评", "figures/originals/orig_shinkaevolve_arch.png"),
    ("原图 7-B：Google DeepMind AlphaEvolve（arXiv:2506.13131, Fig. 2）原始系统架构与分布式控制循环伪代码", "figures/originals/orig_alphaevolve_arch.png"),
    ("原图 7-C：UC Berkeley AdaEvolve（arXiv:2602.20133, Fig. 1）原始三层自适应控制器架构与演化曲线", "figures/originals/orig_adaevolve_arch.png"),
    ("原图 7-D：UC Berkeley EvoX（arXiv:2602.23413, Fig. 1）原始双层元演化搜索策略架构图", "figures/originals/orig_evox_arch.png"),
    ("原图 7-E：Meta AI HyperAgents（arXiv:2603.19461, Fig. 1）DGM vs. DGM-HyperAgents 元认知自修改架构对比原图", "figures/originals/orig_hyperagents_arch.png"),
    ("原图 7-F：AReaL（NeurIPS 2025, arXiv:2505.24298, Fig. 1）原始全异步解耦强化学习系统架构图", "figures/originals/orig_areal_arch.png"),
    ("图 9：2025–2026 头部科技巨头（OpenAI、Anthropic、Amazon、Microsoft）RSI 落地实践、算力路线与治理博弈全景图谱", "figures/fig9_bigtech_rsi_practices.png"),
    ("图 10：华为昇腾 CANNBot-RSI 四层无环依赖软件架构、CANNBot 七仓生态协同版图、Artifact-RSI / Knowledge-RSI 双核数据流及多代昇腾硬件支持矩阵全景", "figures/fig10_cannbot_rsi_architecture.png"),
    ("图 12：Meta PyTorch 开源 KernelAgent 源码全栈架构解构及与 Meta 内部 KernelEvolve（ISCA 2026）七维本质对照全景图", "figures/fig12_kernelagent_vs_kernelevolve.png"),
    ("原图 12-A：Sakana AI Darwin Gödel Machine（arXiv:2505.22954, Fig. 1）原始开放式谱系归档与源码自修改闭环图", "figures/originals/orig_dgm_arch.png"),
    ("原图 12-B：Absolute Zero Reasoner（arXiv:2505.03335, Fig. 2）原始零数据 Proposer/Solver 自博弈三模态推理架构图", "figures/originals/orig_azr_arch.png"),
]


def _rgb_hex6(rgb: dict | None) -> str | None:
    if not rgb:
        return None
    r = int(round(rgb.get("red", 0.0) * 255))
    g = int(round(rgb.get("green", 0.0) * 255))
    b = int(round(rgb.get("blue", 0.0) * 255))
    if r == 255 and g == 255 and b == 255:
        return None
    return f"{r:02X}{g:02X}{b:02X}"


def _shading_hex6(para: dict) -> str | None:
    shd = para.get("paragraphStyle", {}).get("shading", {})
    bg = shd.get("backgroundColor", {}).get("color", {}).get("rgbColor")
    return _rgb_hex6(bg)


def _para_to_md(para: dict, fig_idx: list[int]) -> str:
    elems = para.get("elements", [])
    if any("inlineObjectElement" in e for e in elems):
        idx = fig_idx[0]
        fig_idx[0] += 1
        assert idx < len(FIGURES_IN_ORDER), f"Unexpected extra image #{idx + 1}"
        alt, rel = FIGURES_IN_ORDER[idx]
        return f"![{alt}]({rel})"

    ps = para.get("paragraphStyle", {})
    style = ps.get("namedStyleType", "NORMAL_TEXT")
    is_bullet = bool(para.get("bullet"))
    shd_hex = _shading_hex6(para)

    parts = []
    all_italic = True
    has_text = False
    for el in elems:
        tr = el.get("textRun")
        if not tr:
            continue
        txt = tr.get("content", "").replace("\v", " ").replace("\n", "")
        if not txt:
            continue
        ts = tr.get("textStyle", {})
        if txt.strip():
            has_text = True
            if not ts.get("italic"):
                all_italic = False
        url = ts.get("link", {}).get("url")
        bold = bool(ts.get("bold"))

        if url and txt.strip():
            m = re.match(r"^(\s*)(.*?)(\s*)$", txt, re.S)
            parts.append(f"{m.group(1)}[{m.group(2)}]({url}){m.group(3)}")
        elif bold and txt.strip() and style not in ("TITLE", "HEADING_1", "HEADING_2", "HEADING_3"):
            m = re.match(r"^(\s*)(.*?)(\s*)$", txt, re.S)
            parts.append(f"{m.group(1)}**{m.group(2)}**{m.group(3)}")
        else:
            parts.append(txt)

    if not has_text:
        return ""

    text = "".join(parts).strip()
    text = re.sub(r"\*\*\*\*", "", text)
    text = re.sub(r"\*\*\s+\*\*", " ", text)

    clean_h = re.sub(r"^\*\*(.+)\*\*$", r"\1", text).strip()
    if style in ("TITLE", "HEADING_1") or (
        clean_h.startswith("递归自我改进（RSI）学术综述") and len(clean_h) < 60
    ):
        return f"# {clean_h}"
    if style == "HEADING_2":
        return f"## {clean_h}"
    if style == "HEADING_3":
        return f"### {clean_h}"
    if is_bullet:
        return f"- {text}"
    if shd_hex:
        return f"> {text}"
    if all_italic and not text.startswith("*"):
        return f"*{text}*"
    return text


def _table_to_md(tbl: dict) -> str:
    rows = []
    for tr in tbl.get("tableRows", []):
        cells = []
        for tc in tr.get("tableCells", []):
            cell_paras = []
            for cel in tc.get("content", []):
                p = cel.get("paragraph")
                if not p:
                    continue
                t = "".join(
                    e.get("textRun", {}).get("content", "")
                    for e in p.get("elements", [])
                ).strip()
                if t:
                    cell_paras.append(t)
            cell_txt = " ".join(cell_paras)
            cell_txt = re.sub(r"\s+", " ", cell_txt).replace("|", "\\|")
            cells.append(cell_txt)
        if cells:
            rows.append(cells)
    if not rows:
        return ""
    ncols = max(len(r) for r in rows)
    norm = [r + [""] * (ncols - len(r)) for r in rows]
    lines = [
        "| " + " | ".join(norm[0]) + " |",
        "| " + " | ".join(["---"] * ncols) + " |",
    ]
    for r in norm[1:]:
        lines.append("| " + " | ".join(r) + " |")
    return "\n".join(lines)


# ==============================================================================
# PURE-PYTHON NATIVE OOXML (.docx) BUILDER
# ==============================================================================

CONTENT_TYPES_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="png" ContentType="image/png"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>
</Types>"""

ROOT_RELS_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

STYLES_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault><w:rPr>
      <w:rFonts w:ascii="Roboto" w:hAnsi="Roboto" w:eastAsia="Noto Sans CJK SC"/>
      <w:sz w:val="21"/><w:szCs w:val="21"/><w:color w:val="202124"/>
    </w:rPr></w:rPrDefault>
    <w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault>
  </w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>
  <w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/>
    <w:pPr><w:spacing w:before="120" w:after="160"/></w:pPr>
    <w:rPr><w:b/><w:color w:val="1E2761"/><w:sz w:val="40"/><w:szCs w:val="40"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/>
    <w:pPr><w:keepNext/><w:spacing w:before="320" w:after="120"/></w:pPr>
    <w:rPr><w:b/><w:color w:val="1E2761"/><w:sz w:val="30"/><w:szCs w:val="30"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/>
    <w:pPr><w:keepNext/><w:spacing w:before="240" w:after="80"/></w:pPr>
    <w:rPr><w:b/><w:color w:val="0F5B78"/><w:sz w:val="26"/><w:szCs w:val="26"/></w:rPr>
  </w:style>
</w:styles>"""

NUMBERING_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:numbering xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:abstractNum w:abstractNumId="0">
    <w:lvl w:ilvl="0">
      <w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="•"/>
      <w:lvlJc w:val="left"/>
      <w:pPr><w:ind w:left="360" w:hanging="180"/></w:pPr>
    </w:lvl>
  </w:abstractNum>
  <w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>
</w:numbering>"""


def _build_docx(content: list[dict], out_docx: pathlib.Path) -> None:
    rels: list[tuple[str, str, str, bool]] = [
        ("rId1", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles", "styles.xml", False),
        ("rId2", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering", "numbering.xml", False),
    ]
    next_rid = [3]
    media_files: list[tuple[str, pathlib.Path]] = []
    fig_idx = [0]
    docpr_id = [1]

    def alloc_rel(rtype: str, target: str, external: bool = False) -> str:
        rid = f"rId{next_rid[0]}"
        next_rid[0] += 1
        rels.append((rid, rtype, target, external))
        return rid

    def run_xml(tr: dict, force_sz: int | None = None, force_bold: bool = False, force_color: str | None = None) -> str:
        txt = tr.get("content", "").replace("\v", " ").replace("\n", "")
        if not txt:
            return ""
        ts = tr.get("textStyle", {})
        url = ts.get("link", {}).get("url")
        bold = force_bold or bool(ts.get("bold"))
        italic = bool(ts.get("italic"))
        fg = force_color or _rgb_hex6(ts.get("foregroundColor", {}).get("color", {}).get("rgbColor"))
        sz = force_sz
        if sz is None and ts.get("fontSize", {}).get("magnitude"):
            sz = int(round(ts["fontSize"]["magnitude"] * 2))

        rpr = ['<w:rFonts w:ascii="Roboto" w:hAnsi="Roboto" w:eastAsia="Noto Sans CJK SC"/>']
        if bold:
            rpr.append("<w:b/>")
        if italic:
            rpr.append("<w:i/>")
        if url:
            rpr.append('<w:color w:val="1A73E8"/><w:u w:val="single"/>')
        elif fg:
            rpr.append(f'<w:color w:val="{fg}"/>')
        if sz:
            rpr.append(f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>')

        r_xml = f'<w:r><w:rPr>{"".join(rpr)}</w:rPr><w:t xml:space="preserve">{xesc(txt)}</w:t></w:r>'
        if url:
            rid = alloc_rel("http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", url, external=True)
            return f'<w:hyperlink r:id="{rid}">{r_xml}</w:hyperlink>'
        return r_xml

    def image_para_xml(idx: int) -> str:
        alt, rel_path = FIGURES_IN_ORDER[idx]
        img_file = SURVEY_DIR / rel_path
        with Image.open(img_file) as im:
            iw, ih = im.size
        cx = int(6.3 * 914400)  # 6.3 inches
        cy = int(cx * ih / iw)
        if cy > int(8.2 * 914400):
            cy = int(8.2 * 914400)
            cx = int(cy * iw / ih)
        media_name = f"media/image{idx + 1}.png"
        media_files.append((f"word/{media_name}", img_file))
        rid = alloc_rel("http://schemas.openxmlformats.org/officeDocument/2006/relationships/image", media_name, external=False)
        did = docpr_id[0]
        docpr_id[0] += 1
        return (
            '<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:before="120" w:after="60"/></w:pPr>'
            '<w:r><w:drawing>'
            '<wp:inline distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{cx}" cy="{cy}"/>'
            f'<wp:docPr id="{did}" name="Figure {did}" descr="{xesc(alt)}"/>'
            '<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            '<pic:pic>'
            f'<pic:nvPicPr><pic:cNvPr id="{did}" name="image{idx + 1}.png"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
            '</pic:pic></a:graphicData></a:graphic>'
            '</wp:inline></w:drawing></w:r></w:p>'
        )

    body_parts: list[str] = []
    for el in content:
        if "paragraph" in el:
            p = el["paragraph"]
            elems = p.get("elements", [])
            if any("inlineObjectElement" in e for e in elems):
                idx = fig_idx[0]
                fig_idx[0] += 1
                body_parts.append(image_para_xml(idx))
                continue

            plain = "".join(e.get("textRun", {}).get("content", "") for e in elems).strip()
            if not plain:
                continue

            ps = p.get("paragraphStyle", {})
            style = ps.get("namedStyleType", "NORMAL_TEXT")
            is_bullet = bool(p.get("bullet"))
            shd_hex = _shading_hex6(p)

            ppr = []
            if style in ("TITLE", "HEADING_1") or (plain.startswith("递归自我改进（RSI）学术综述") and len(plain) < 60):
                ppr.append('<w:pStyle w:val="Title"/>')
            elif style == "HEADING_2":
                ppr.append('<w:pStyle w:val="Heading2"/>')
            elif style == "HEADING_3":
                ppr.append('<w:pStyle w:val="Heading3"/>')
            elif is_bullet:
                ppr.append('<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr><w:spacing w:after="60" w:line="276" w:lineRule="auto"/>')
            elif shd_hex:
                ppr.append(
                    f'<w:shd w:val="clear" w:color="auto" w:fill="{shd_hex}"/>'
                    '<w:ind w:left="160" w:right="160"/>'
                    '<w:spacing w:before="100" w:after="140" w:line="276" w:lineRule="auto"/>'
                )
            runs = "".join(run_xml(e["textRun"]) for e in elems if "textRun" in e)
            ppr_xml = f'<w:pPr>{"".join(ppr)}</w:pPr>' if ppr else ""
            body_parts.append(f"<w:p>{ppr_xml}{runs}</w:p>")

        elif "table" in el:
            rows = el["table"].get("tableRows", [])
            if not rows:
                continue
            ncols = max(len(r.get("tableCells", [])) for r in rows)
            tbl_w = 9360  # 6.5 in in dxa
            col_w = tbl_w // max(ncols, 1)
            t_parts = [
                '<w:tbl><w:tblPr>'
                f'<w:tblW w:w="{tbl_w}" w:type="dxa"/>'
                '<w:tblBorders>'
                '<w:top w:val="single" w:sz="4" w:space="0" w:color="DADCE0"/>'
                '<w:left w:val="single" w:sz="4" w:space="0" w:color="DADCE0"/>'
                '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="DADCE0"/>'
                '<w:right w:val="single" w:sz="4" w:space="0" w:color="DADCE0"/>'
                '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="DADCE0"/>'
                '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="DADCE0"/>'
                '</w:tblBorders>'
                '<w:tblCellMar><w:top w:w="60" w:type="dxa"/><w:left w:w="80" w:type="dxa"/>'
                '<w:bottom w:w="60" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar>'
                '</w:tblPr>'
                '<w:tblGrid>' + "".join(f'<w:gridCol w:w="{col_w}"/>' for _ in range(ncols)) + '</w:tblGrid>'
            ]
            for r_i, tr in enumerate(rows):
                hdr_flag = "<w:tblHeader/>" if r_i == 0 else ""
                t_parts.append(f"<w:tr><w:trPr>{hdr_flag}</w:trPr>")
                for tc in tr.get("tableCells", []):
                    fill = "E8F0FE" if r_i == 0 else ("F8FAFC" if r_i % 2 == 0 else "FFFFFF")
                    c_paras = []
                    for cel in tc.get("content", []):
                        cp = cel.get("paragraph")
                        if not cp:
                            continue
                        c_runs = "".join(
                            run_xml(
                                e["textRun"],
                                force_sz=16,
                                force_bold=(r_i == 0),
                                force_color=("1E2761" if r_i == 0 else None),
                            )
                            for e in cp.get("elements", [])
                            if "textRun" in e
                        )
                        if c_runs:
                            c_paras.append(f'<w:p><w:pPr><w:spacing w:after="40" w:line="240" w:lineRule="auto"/></w:pPr>{c_runs}</w:p>')
                    if not c_paras:
                        c_paras.append("<w:p/>")
                    t_parts.append(
                        f'<w:tc><w:tcPr><w:tcW w:w="{col_w}" w:type="dxa"/>'
                        f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/></w:tcPr>'
                        + "".join(c_paras)
                        + "</w:tc>"
                    )
                t_parts.append("</w:tr>")
            t_parts.append("</w:tbl>")
            body_parts.append("".join(t_parts))

    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document '
        'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<w:body>'
        + "".join(body_parts)
        + '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/>'
        '<w:pgMar w:top="1080" w:right="1080" w:bottom="1080" w:left="1080"/></w:sectPr>'
        '</w:body></w:document>'
    )

    rel_lines = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
                 '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
    for rid, rtype, target, external in rels:
        mode = ' TargetMode="External"' if external else ""
        rel_lines.append(f'  <Relationship Id="{rid}" Type="{rtype}" Target="{xesc(target)}"{mode}/>')
    rel_lines.append("</Relationships>")
    doc_rels_xml = "\n".join(rel_lines)

    with zipfile.ZipFile(out_docx, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", CONTENT_TYPES_XML)
        zf.writestr("_rels/.rels", ROOT_RELS_XML)
        zf.writestr("word/styles.xml", STYLES_XML)
        zf.writestr("word/numbering.xml", NUMBERING_XML)
        zf.writestr("word/_rels/document.xml.rels", doc_rels_xml)
        zf.writestr("word/document.xml", doc_xml)
        for arcname, fp in media_files:
            zf.write(fp, arcname=arcname)

    print(f"Exported DOCX:     {out_docx} ({out_docx.stat().st_size / 1024 / 1024:.2f} MB, {len(media_files)} embedded PNGs)")


def convert(json_path: pathlib.Path, out_md: pathlib.Path, out_docx: pathlib.Path) -> None:
    data = json.loads(json_path.read_text(encoding="utf-8"))
    content = data.get("content") or data.get("body", {}).get("content", [])

    md_blocks = []
    fig_idx = [0]
    for el in content:
        if "paragraph" in el:
            blk = _para_to_md(el["paragraph"], fig_idx)
            if blk:
                md_blocks.append(blk)
        elif "table" in el:
            blk = _table_to_md(el["table"])
            if blk:
                md_blocks.append(blk)
    assert fig_idx[0] == len(FIGURES_IN_ORDER), f"Figure count mismatch: got {fig_idx[0]}, expected {len(FIGURES_IN_ORDER)}"

    md_text = "\n\n".join(md_blocks) + "\n"
    out_md.write_text(md_text, encoding="utf-8")
    print(f"Exported Markdown: {out_md} ({len(md_text):,} chars, {fig_idx[0]} figures)")

    _build_docx(content, out_docx)


if __name__ == "__main__":
    src = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/gdoc_live_r21_final.json")
    convert(src, SURVEY_DIR / "RSI_Academic_Survey_2026.md", SURVEY_DIR / "14_RSI_Academic_Survey_2026.docx")
