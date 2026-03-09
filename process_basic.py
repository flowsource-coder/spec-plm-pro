from pdf2image import convert_from_path
import os

pdf_path = "/Users/terrybot/.openclaw/media/inbound/file_18---4836bf56-75b8-434a-b799-9c39b1e893cf.pdf"
output_dir = "/Users/terrybot/spec-plm-tool/extracted_basic"

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

print(f"Extracting pages from {pdf_path} to {output_dir}...")
images = convert_from_path(pdf_path, dpi=200)
for i, image in enumerate(images):
    path = os.path.join(output_dir, f"page_{i+1}.png")
    image.save(path, "PNG")
    print(f"Extracted: {path}")
