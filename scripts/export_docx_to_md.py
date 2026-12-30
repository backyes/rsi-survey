#!/usr/bin/env python3
"""Convert the synced RSI Academic Survey DOCX into clean GitHub-Flavored Markdown."""

import pathlib
import re
import zipfile
import xml.etree.ElementTree as ET

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
}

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


def _run_text(r_el) -> str:
    parts = []
    for child in r_el:
        tag = child.tag.split("}")[-1]
        if tag == "t" and child.text:
            parts.append(child.text)
        elif tag == "tab":
            parts.append(" ")
        elif tag == "br":
            parts.append(" ")
    txt = "".join(parts)
    if not txt:
        return ""
    rpr = r_el.find("w:rPr", NS)
    is_bold = False
    if rpr is not None:
        b = rpr.find("w:b", NS)
        if b is not None and b.attrib.get(f"{{{NS['w']}}}val", "1") not in ("0", "false"):
            is_bold = True
    if is_bold and txt.strip():
        m = re.match(r"^(\s*)(.*?)(\s*)$", txt, re.S)
        return f"{m.group(1)}**{m.group(2)}**{m.group(3)}"
    return txt


def _para_to_md(p_el, rels: dict[str, str], fig_counter: list[int]) -> str:
    # Check if paragraph contains an inline drawing (figure)
    if p_el.find(".//w:drawing", NS) is not None:
        idx = fig_counter[0]
        fig_counter[0] += 1
        if idx < len(FIGURES_IN_ORDER):
            alt, rel_path = FIGURES_IN_ORDER[idx]
            return f"![{alt}]({rel_path})"
        return ""

    ppr = p_el.find("w:pPr", NS)
    style_val = ""
    is_bullet = False
    is_callout = False
    if ppr is not None:
        pstyle = ppr.find("w:pStyle", NS)
        if pstyle is not None:
            style_val = pstyle.attrib.get(f"{{{NS['w']}}}val", "")
        if ppr.find("w:numPr", NS) is not None:
            is_bullet = True
        shd = ppr.find("w:shd", NS)
        if shd is not None:
            fill = shd.attrib.get(f"{{{NS['w']}}}fill", "").upper()
            if fill and fill not in ("AUTO", "FFFFFF"):
                is_callout = True

    parts = []
    for child in p_el:
        tag = child.tag.split("}")[-1]
        if tag == "r":
            parts.append(_run_text(child))
        elif tag == "hyperlink":
            rid = child.attrib.get(f"{{{NS['r']}}}id", "")
            url = rels.get(rid, "")
            link_txt = "".join(t.text or "" for t in child.findall(".//w:t", NS)).strip()
            if link_txt and url:
                parts.append(f"[{link_txt}]({url})")
            elif link_txt:
                parts.append(link_txt)

    text = "".join(parts).strip()
    # Merge adjacent bold markers caused by split XML runs
    text = re.sub(r"\*\*\*\*", "", text)
    if not text:
        return ""

    # Headings (strip redundant outer bold markers)
    clean_heading = re.sub(r"^\*\*(.+)\*\*$", r"\1", text).strip()
    if style_val in ("Title", "Heading1") or (
        clean_heading.startswith("递归自我改进（RSI）学术综述") and len(clean_heading) < 60
    ):
        return f"# {clean_heading}"
    if style_val == "Heading2":
        return f"## {clean_heading}"
    if style_val == "Heading3":
        return f"### {clean_heading}"
    if style_val == "Heading4":
        return f"#### {clean_heading}"

    # Captions (both synthesis 图 N： and original paper 原图 X-Y：)
    if re.match(r"^(?:原图\s*[0-9A-Za-z-]+|图\s*\d+)：", clean_heading):
        return f"*{clean_heading}*"

    if is_bullet:
        return f"- {text}"
    if is_callout:
        return f"> {text}"

    # Reference list items
    if re.match(r"^(\*\*)?\[\d+\]", text):
        return text

    return text


def _table_to_md(tbl_el, rels: dict[str, str]) -> str:
    rows = []
    for tr in tbl_el.findall("./w:tr", NS):
        cells = []
        for tc in tr.findall("./w:tc", NS):
            cell_parts = []
            for p_el in tc.findall("./w:p", NS):
                t = "".join(x.text or "" for x in p_el.findall(".//w:t", NS)).strip()
                if t:
                    cell_parts.append(t)
            cell_txt = " ".join(cell_parts).replace("|", "\\|").replace("\n", " ").strip()
            cells.append(cell_txt)
        rows.append(cells)

    if not rows:
        return ""
    ncols = max(len(r) for r in rows)
    norm_rows = [r + [""] * (ncols - len(r)) for r in rows]
    lines = [
        "| " + " | ".join(norm_rows[0]) + " |",
        "| " + " | ".join(["---"] * ncols) + " |",
    ]
    for r in norm_rows[1:]:
        lines.append("| " + " | ".join(r) + " |")
    return "\n".join(lines)


def convert_docx_to_md(docx_path: pathlib.Path, out_md: pathlib.Path) -> None:
    with zipfile.ZipFile(docx_path) as z:
        doc_xml = ET.fromstring(z.read("word/document.xml"))
        rels_xml = ET.fromstring(z.read("word/_rels/document.xml.rels"))

    rels = {
        el.attrib["Id"]: el.attrib["Target"]
        for el in rels_xml
        if el.attrib.get("Type", "").endswith("/hyperlink")
    }

    body = doc_xml.find("w:body", NS)
    assert body is not None
    blocks = []
    fig_counter = [0]

    for child in body:
        tag = child.tag.split("}")[-1]
        if tag == "p":
            md = _para_to_md(child, rels, fig_counter)
            if md:
                blocks.append(md)
        elif tag == "tbl":
            md = _table_to_md(child, rels)
            if md:
                blocks.append(md)

    content = "\n\n".join(blocks) + "\n"
    out_md.write_text(content, encoding="utf-8")
    print(f"Exported Markdown: {out_md} ({len(content):,} chars, {fig_counter[0]} figures, {len(rels)} links)")


if __name__ == "__main__":
    root = pathlib.Path(__file__).resolve().parents[1]
    convert_docx_to_md(
        root / "survey" / "14_RSI_Academic_Survey_2026.docx",
        root / "survey" / "RSI_Academic_Survey_2026.md",
    )
