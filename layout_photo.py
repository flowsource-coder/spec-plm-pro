from PIL import Image, ImageOps
import os

input_path = "/Users/terrybot/.openclaw/media/inbound/file_45---5ee31b9b-199a-4066-922c-0a0bb89d653d.jpg"
output_dir = "/Users/terrybot/.openclaw/media/outbound"
output_path = os.path.join(output_dir, "thailand_visa_photo_6inch.jpg")

os.makedirs(output_dir, exist_ok=True)

# Constants
DPI = 300
PAPER_W_INCH = 6
PAPER_H_INCH = 4
PHOTO_W_CM = 4
PHOTO_H_CM = 6

# Convert dimensions to pixels
paper_w_px = PAPER_W_INCH * DPI
paper_h_px = PAPER_H_INCH * DPI
photo_w_px = int((PHOTO_W_CM / 2.54) * DPI)
photo_h_px = int((PHOTO_H_CM / 2.54) * DPI)

# Open source
img = Image.open(input_path)

# 1. Resize and crop to 4x6 aspect ratio
# target ratio is 4/6 = 0.666
img = ImageOps.fit(img, (photo_w_px, photo_h_px), centering=(0.5, 0.5))

# 2. Create blank 4x6 inch canvas (Landscape)
canvas = Image.new('RGB', (paper_w_px, paper_h_px), (255, 255, 255))

# 3. Rotate photo to fit more (Landscape orientation of the portrait photo)
# Now photo is photo_h_px (w) x photo_w_px (h)
photo_rot = img.rotate(90, expand=True)
p_w, p_h = photo_rot.size # 708 x 472

# Paste 4 copies (2x2 grid)
margin_x = (paper_w_px - (p_w * 2)) // 3
margin_y = (paper_h_px - (p_h * 2)) // 3

for r in range(2):
    for c in range(2):
        x = margin_x + c * (p_w + margin_x)
        y = margin_y + r * (p_h + margin_y)
        canvas.paste(photo_rot, (x, y))

# Save
canvas.save(output_path, dpi=(DPI, DPI), quality=95)
print(f"Generated: {output_path}")
