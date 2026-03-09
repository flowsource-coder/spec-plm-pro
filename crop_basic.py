from PIL import Image
import os

page1_path = "/Users/terrybot/spec-plm-tool/extracted_basic/page_1.png"
page12_path = "/Users/terrybot/spec-plm-tool/extracted_basic/page_12.png"
output_dir = "/Users/terrybot/spec-plm-tool/extracted_basic/images"

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

img1 = Image.open(page1_path)
w, h = img1.size

# Product image
product_img = img1.crop((int(w*0.7), int(h*0.12), int(w*0.85), int(h*0.23)))
product_img.save(os.path.join(output_dir, "product.png"))

# Diagram
diagram_img = img1.crop((int(w*0.62), int(h*0.25), int(w*0.85), int(h*0.39)))
diagram_img.save(os.path.join(output_dir, "diagram.png"))

img12 = Image.open(page12_path)
w12, h12 = img12.size
# Outline
outline_img = img12.crop((int(w12*0.15), int(h12*0.12), int(w12*0.85), int(h12*0.45)))
outline_img.save(os.path.join(output_dir, "outline.png"))

print(f"Extracted key images to {output_dir}")
