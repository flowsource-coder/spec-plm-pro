import os
import cv2
import fitz  # PyMuPDF
import numpy as np
from PIL import Image
from ultralytics import YOLO
from huggingface_hub import hf_hub_download
import base64
from io import BytesIO
import torch

class YOLOFigureExtractor:
    def __init__(self, model_id="vaivTA/yolov8x_doclaynet"):
        """
        Initialize the YOLO-based figure extractor.
        Uses a DocLayNet-fine-tuned YOLOv8 model.
        """
        print(f"Initializing YOLO model from {model_id}...")
        # Download model from HF (usually 'weights/best.pt' for these YOLO repos)
        try:
            model_path = hf_hub_download(repo_id=model_id, filename="weights/best.pt")
        except Exception:
            # Fallback for some repos that might have a different structure
            model_path = hf_hub_download(repo_id=model_id, filename="best.pt")
            
        # Forces CPU to avoid MPS/OpenMP crashes on some systems
        self.model = YOLO(model_path).to('cpu')
        # DocLayNet classes: 0:Caption, 1:Footnote, 2:Formula, 3:List-item, 4:Page-footer, 
        # 5:Page-header, 6:Picture, 7:Section-header, 8:Table, 9:Text, 10:Title
        self.target_class_id = 6  # 'Picture' usually contains Figures/Charts in DocLayNet
        print("Model loaded successfully on CPU.")

    def extract_figures(self, pdf_path, output_dir="extracted_figures", dpi=300, conf_threshold=0.25):
        """
        Renders PDF pages to high-res images and uses YOLO to detect and crop figures.
        """
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        doc = fitz.open(pdf_path)
        extracted_data = []

        for page_idx in range(len(doc)):
            page = doc[page_idx]
            print(f"Processing Page {page_idx + 1}...")

            # 1. Render page to image
            # High-res is good for detecting details, but let's cap it slightly to avoid memory issues
            zoom = dpi / 72
            mat = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=mat)
            
            # Convert to PIL Image for YOLO
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            
            # 2. YOLO Inference
            # device='cpu' explicitly
            results = self.model.predict(img, conf=conf_threshold, device='cpu', verbose=False)
            
            for result in results:
                boxes = result.boxes
                for i, box in enumerate(boxes):
                    cls = int(box.cls[0])
                    # Filter for 'Picture' class (Class 6 in DocLayNet)
                    if cls == self.target_class_id:
                        conf = float(box.conf[0])
                        xyxy = box.xyxy[0].cpu().numpy()
                        x1, y1, x2, y2 = map(int, xyxy)
                        
                        # Add a small padding (10px) to crops
                        padding = 10
                        x1 = max(0, x1 - padding)
                        y1 = max(0, y1 - padding)
                        x2 = min(img.width, x2 + padding)
                        y2 = min(img.height, y2 + padding)

                        # 3. Crop and Save
                        crop = img.crop((x1, y1, x2, y2))
                        
                        filename = f"page_{page_idx+1}_fig_{i+1}.png"
                        save_path = os.path.join(output_dir, filename)
                        crop.save(save_path)
                        
                        # Base64 for preview
                        buffered = BytesIO()
                        crop.save(buffered, format="PNG")
                        img_b64 = base64.b64encode(buffered.getvalue()).decode()

                        extracted_data.append({
                            "page": page_idx + 1,
                            "box": [x1, y1, x2, y2],
                            "confidence": conf,
                            "local_path": save_path,
                            "base64": img_b64
                        })
                        print(f"  - Extracted Figure {i+1} (Conf: {conf:.2f})")

        doc.close()
        return extracted_data

if __name__ == "__main__":
    # Test path
    test_pdf = "/Users/terrybot/.openclaw/media/inbound/file_151---04190104-f15f-4514-98d2-16041cf69b35.pdf"
    extractor = YOLOFigureExtractor()
    figures = extractor.extract_figures(test_pdf)
    print(f"\nDone. Extracted {len(figures)} figures total.")
