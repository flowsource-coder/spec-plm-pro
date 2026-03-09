import os
import cv2
import fitz  # PyMuPDF
import numpy as np
from PIL import Image
import base64
from io import BytesIO

class CVFigureExtractor:
    def __init__(self):
        """
        Fallback CV Extractor using traditional Computer Vision.
        """
        print("Initializing traditional CV-based extractor...")

    def extract_figures(self, pdf_path, output_dir="extracted_figures", dpi=200):
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        doc = fitz.open(pdf_path)
        extracted_data = []

        for page_idx in range(len(doc)):
            page = doc[page_idx]
            print(f"Processing Page {page_idx + 1}...")

            zoom = dpi / 72
            mat = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=mat)
            img_np = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
            
            # Convert to BGR for OpenCV
            if pix.n == 4: # RGBA
                img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGBA2BGR)
            else: # RGB
                img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)

            gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
            
            # Morphological operations to highlight rectangular regions (like charts)
            # Binary threshold
            _, binary = cv2.threshold(gray, 245, 255, cv2.THRESH_BINARY_INV)
            
            # Find contours
            contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for i, cnt in enumerate(contours):
                x, y, w, h = cv2.boundingRect(cnt)
                
                # Filter for "Figure-like" dimensions
                # 1. Minimum size
                if w > 150 and h > 100:
                    # 2. Aspect ratio check (not a long thin line)
                    ratio = w / h
                    if 0.2 < ratio < 5.0:
                        # 3. Avoid full page crops
                        if w < pix.width * 0.95 and h < pix.height * 0.95:
                            crop_bgr = img_bgr[y:y+h, x:x+w]
                            
                            filename = f"page_{page_idx+1}_cv_fig_{i+1}.png"
                            save_path = os.path.join(output_dir, filename)
                            cv2.imwrite(save_path, crop_bgr)
                            
                            _, buffer = cv2.imencode('.png', crop_bgr)
                            img_b64 = base64.b64encode(buffer).decode()

                            extracted_data.append({
                                "page": page_idx + 1,
                                "box": [x, y, x+w, y+h],
                                "confidence": 1.0,
                                "local_path": save_path,
                                "base64": img_b64
                            })
                            print(f"  - Extracted CV Figure {i+1} at [{x}, {y}, {w}, {h}]")

        doc.close()
        return extracted_data

if __name__ == "__main__":
    test_pdf = "/Users/terrybot/.openclaw/media/inbound/file_151---04190104-f15f-4514-98d2-16041cf69b35.pdf"
    extractor = CVFigureExtractor()
    figures = extractor.extract_figures(test_pdf)
    print(f"\nDone. Extracted {len(figures)} figures via CV.")
