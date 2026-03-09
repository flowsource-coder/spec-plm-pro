from pdf2image import convert_from_path
import os

pdf_path = "/Users/terrybot/.openclaw/media/inbound/file_5---d0a78a2f-0239-425e-a39f-81728bc38ee7.pdf"
output_dir = "/Users/terrybot/spec-plm-tool/extracted_curves"

try:
    print(f"Converting PDF: {pdf_path}")
    images = convert_from_path(pdf_path, dpi=200)
    for i, image in enumerate(images):
        path = os.path.join(output_dir, f"page_{i+1}.png")
        image.save(path, "PNG")
        print(f"Saved: {path}")
except Exception as e:
    print(f"Error: {e}")
