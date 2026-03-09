import fitz # PyMuPDF
import os

pdf_path = "/Users/terrybot/.openclaw/media/inbound/file_5---d0a78a2f-0239-425e-a39f-81728bc38ee7.pdf"
output_dir = "/Users/terrybot/spec-plm-tool/extracted_drawings"
os.makedirs(output_dir, exist_ok=True)

doc = fitz.open(pdf_path)
for i, page in enumerate(doc):
    print(f"Analyzing Page {i+1}...")
    paths = page.get_drawings()
    print(f"Found {len(paths)} drawing paths on Page {i+1}")
    
    if len(paths) > 10: # Likely a complex figure
        pix = page.get_pixmap(dpi=300)
        path = os.path.join(output_dir, f"page_{i+1}_full.png")
        pix.save(path)
        print(f"Saved full rendering of Page {i+1} to {path}")

doc.close()
