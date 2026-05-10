from __future__ import annotations

from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt
from docx.oxml.ns import qn


def create_docx_report(title: str, body_md: str, image_paths: list[Path], output_path: Path) -> Path:
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "宋体"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    style.font.size = Pt(11)

    doc.add_heading(title, level=0)
    for para in body_md.splitlines():
        if not para.strip():
            doc.add_paragraph("")
            continue
        if para.startswith("# "):
            doc.add_heading(para[2:].strip(), level=1)
        elif para.startswith("## "):
            doc.add_heading(para[3:].strip(), level=2)
        elif para.startswith("### "):
            doc.add_heading(para[4:].strip(), level=3)
        else:
            doc.add_paragraph(para)

    if image_paths:
        doc.add_page_break()
        doc.add_heading("附图", level=1)
        for img in image_paths:
            if img.exists():
                doc.add_paragraph(img.name)
                doc.add_picture(str(img), width=Inches(5.8))

    doc.save(output_path)
    return output_path


def create_structured_report(title: str, sections: list[tuple[str, str]], output_path: Path, image_paths: list[Path] | None = None) -> Path:
    lines = [f"# {title}"]
    for sec_title, sec_body in sections:
        lines.append(f"\n## {sec_title}")
        lines.append(sec_body)
    return create_docx_report(title, "\n".join(lines), image_paths or [], output_path)


def append_images_section(md_text: str, image_paths: list[Path]) -> str:
    if not image_paths:
        return md_text
    lines = [md_text.rstrip(), "", "## 附图"]
    for img in image_paths:
        lines.append(f"- {img.name}")
    return "\n".join(lines)
