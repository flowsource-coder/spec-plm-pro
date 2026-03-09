from PIL import Image
import os

pdf_pages_dir = "/Users/terrybot/spec-plm-tool/extracted_basic"
output_dir = "/Users/terrybot/spec-plm-tool/extracted_basic/images/curves"

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

# Extraction logic for curves from pages 5 to 11
# Each page typically has 2 or 4 curves. 
# For now, I'll extract them as full page or half page blocks.
pages_to_process = range(5, 12)

for p in pages_to_process:
    img_path = os.path.join(pdf_pages_dir, f"page_{p}.png")
    if not os.path.exists(img_path): continue
    
    img = Image.open(img_path)
    w, h = img.size
    
    # Top curve
    top = img.crop((int(w*0.1), int(h*0.1), int(w*0.9), int(h*0.48)))
    top.save(os.path.join(output_dir, f"p{p}_top.png"))
    
    # Bottom curve
    bottom = img.crop((int(w*0.1), int(h*0.52), int(w*0.9), int(h*0.9)))
    bottom.save(os.path.join(output_dir, f"p{p}_bottom.png"))

print(f"Extracted curves from pages 5-11 to {output_dir}")
