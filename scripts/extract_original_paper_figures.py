#!/usr/bin/env python3
"""Reproducibly extract original author architecture figures from arXiv LaTeX (/e-print/) sources."""

import pathlib
import tarfile
import tempfile
import urllib.request

import pymupdf
from PIL import Image

PAPERS = [
    ("kernelevolve", "2512.23236", "arxiv/img/system.pdf",           "orig_kernelevolve_arch.png"),
    ("shinkaevolve", "2509.19349", "figures/f1_conceptual.png",      "orig_shinkaevolve_arch.png"),
    ("alphaevolve",  "2506.13131", "figures/method_detailed.pdf",    "orig_alphaevolve_arch.png"),
    ("adaevolve",    "2602.20133", "figures/adaevolve_fig1_final.pdf","orig_adaevolve_arch.png"),
    ("evox",         "2602.23413", "fig/architecturev0.png",         "orig_evox_arch.png"),
    ("hyperagents",  "2603.19461", "figures/conceptual.pdf",         "orig_hyperagents_arch.png"),
    ("areal",        "2505.24298", "figures/overview.pdf",           "orig_areal_arch.png"),
    ("dgm",          "2505.22954", "figures/conceptual.pdf",         "orig_dgm_arch.png"),
    ("azr",          "2505.03335", "figures/azr.pdf",                "orig_azr_arch.png"),
]


def render_to_png(src_path: pathlib.Path, out_path: pathlib.Path, target_w: int = 1360) -> None:
    if src_path.suffix.lower() == ".pdf":
        doc = pymupdf.open(str(src_path))
        page = doc[0]
        scale = target_w / max(page.rect.width, 1)
        pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        gray = img.convert("L")
        bbox = gray.point(lambda p: 255 if p < 250 else 0).getbbox()
        if bbox:
            pad = 18
            img = img.crop((
                max(0, bbox[0] - pad),
                max(0, bbox[1] - pad),
                min(img.width, bbox[2] + pad),
                min(img.height, bbox[3] + pad),
            ))
    else:
        img = Image.open(src_path).convert("RGB")
    if img.width > target_w:
        img = img.resize((target_w, int(img.height * target_w / img.width)), Image.Resampling.LANCZOS)
    q = img.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    q.save(out_path, format="PNG", optimize=True)


def main() -> None:
    root = pathlib.Path(__file__).resolve().parents[1]
    out_dir = root / "survey" / "figures" / "originals"
    out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = pathlib.Path(tmp)
        for slug, aid, rel_fig, out_name in PAPERS:
            tgz = tmp_path / f"{slug}_{aid}.tar.gz"
            req = urllib.request.Request(
                f"https://arxiv.org/e-print/{aid}",
                headers={"User-Agent": "Mozilla/5.0"},
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                tgz.write_bytes(resp.read())
            pdir = tmp_path / slug
            pdir.mkdir()
            with tarfile.open(tgz, "r:*") as tf:
                tf.extractall(pdir)
            render_to_png(pdir / rel_fig, out_dir / out_name)
            print(f"Extracted {out_name} <- arXiv:{aid} ({rel_fig})")


if __name__ == "__main__":
    main()
