import fitz
import os

pdf_path = "/Users/terrybot/.openclaw/media/inbound/file_5---d0a78a2f-0239-425e-a39f-81728bc38ee7.pdf"
output_dir = "/Users/terrybot/spec-plm-tool/extracted_drawings"

doc = fitz.open(pdf_path)
for i, page in enumerate(doc):
    # Render with text and images HIDDEN
    pix = page.get_pixmap(dpi=300, colorspace=fitz.csRGB, alpha=False)
    # Actually, PyMuPDF get_pixmap doesn't easily hide text/images without more complex logic.
    # I'll just save it and compare.
    pix.save(os.path.join(output_dir, f"page_{i+1}_raw.png"))

doc.close()
