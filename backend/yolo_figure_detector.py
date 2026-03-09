"""
YOLO-based Figure/Chart Detection for PDF Documents
Uses DocLayNet-fine-tuned YOLOv8 model to detect and crop figures from PDF pages
"""

import os
import base64
import tempfile
from typing import List, Dict

# Set environment for CPU inference
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'
os.environ['OMP_NUM_THREADS'] = '1'

import torch
torch.set_num_threads(1)

import fitz  # PyMuPDF
from PIL import Image
import numpy as np


# Model path
MODEL_PATH = "/Users/terrybot/.cache/huggingface/hub/models--vaivTA--yolov8x_doclaynet/snapshots/2ce002306175e1f346930b4881173ce667fc1d86/weights/best.pt"

# DocLayNet classes: 0:Caption, 1:Footnote, 2:Formula, 3:List-item, 4:Page-footer, 
# 5:Page-header, 6:Picture, 7:Section-header, 8:Table, 9:Text, 10:Title
PICTURE_CLASS = 6  # 'Picture' - typically contains figures/charts
TABLE_CLASS = 8     # 'Table'


def load_model():
    """Load YOLO model (lazy loading)"""
    if not hasattr(load_model, 'model'):
        print("Loading YOLO DocLayNet model...")
        from ultralytics import YOLO
        load_model.model = YOLO(MODEL_PATH)
        print("Model loaded!")
    return load_model.model


def render_pdf_page_to_image(pdf_path: str, page_num: int, dpi: int = 200) -> Image.Image:
    """Render PDF page to PIL Image"""
    doc = fitz.open(pdf_path)
    page = doc[page_num]
    
    zoom = dpi / 72
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat)
    
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    doc.close()
    
    return img


def detect_elements_yolo(image: Image.Image, confidence: float = 0.3) -> List[Dict]:
    """
    Detect document elements using YOLO
    
    Returns:
        List of detected elements with bounding boxes
    """
    model = load_model()
    
    # Run inference
    results = model.predict(image, conf=confidence, verbose=False)
    
    elements = []
    for result in results:
        boxes = result.boxes
        if boxes is not None:
            for box in boxes:
                cls = int(box.cls[0])
                conf = float(box.conf[0])
                
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                
                elements.append({
                    'class_id': cls,
                    'class_name': model.names[cls],
                    'confidence': conf,
                    'bbox': [x1, y1, x2, y2],
                    'bbox_norm': [x1/image.width, y1/image.height, x2/image.width, y2/image.height]
                })
    
    return elements


def crop_element(image: Image.Image, bbox: List[float], padding: int = 10) -> Image.Image:
    """Crop element from image"""
    x1, y1, x2, y2 = [int(coord) for coord in bbox]
    
    # Add padding
    x1 = max(0, x1 - padding)
    y1 = max(0, y1 - padding)
    x2 = min(image.width, x2 + padding)
    y2 = min(image.height, y2 + padding)
    
    return image.crop((x1, y1, x2, y2))


def extract_figures_from_pdf(pdf_path: str, dpi: int = 200, confidence: float = 0.3,
                            output_dir: str = None) -> List[Dict]:
    """
    Extract figures from PDF using YOLO detection
    
    Args:
        pdf_path: Path to PDF file
        dpi: Resolution for rendering PDF pages
        confidence: Minimum confidence threshold
        output_dir: Directory to save extracted images
    
    Returns:
        List of extracted figure info
    """
    if output_dir is None:
        output_dir = tempfile.mkdtemp()
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Get number of pages
    doc = fitz.open(pdf_path)
    num_pages = len(doc)
    doc.close()
    
    all_figures = []
    
    print(f"Processing {num_pages} pages with YOLO...")
    
    for page_num in range(num_pages):
        print(f"  Page {page_num + 1}/{num_pages}...")
        
        # Render page to image
        image = render_pdf_page_to_image(pdf_path, page_num, dpi)
        
        # Detect elements
        elements = detect_elements_yolo(image, confidence)
        
        # Filter for pictures (figures/charts)
        figures = [e for e in elements if e['class_id'] == PICTURE_CLASS]
        
        print(f"    Found {len(figures)} figures")
        
        for idx, fig in enumerate(figures):
            # Crop figure
            cropped = crop_element(image, fig['bbox'])
            
            # Save
            output_path = os.path.join(output_dir, f"page{page_num + 1}_figure{idx + 1}.png")
            cropped.save(output_path, "PNG", quality=95)
            
            # Convert to base64
            buffer = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
            cropped.save(buffer.name, "PNG")
            with open(buffer.name, 'rb') as f:
                img_b64 = base64.b64encode(f.read()).decode('utf-8')
            os.unlink(buffer.name)
            
            all_figures.append({
                'page': page_num + 1,
                'figure_num': idx + 1,
                'output_path': output_path,
                'image_b64': img_b64,
                'confidence': fig['confidence'],
                'bbox': fig['bbox'],
                'width': cropped.width,
                'height': cropped.height
            })
    
    print(f"Total extracted: {len(all_figures)} figures")
    return all_figures


def detect_all_elements(pdf_path: str, dpi: int = 200, confidence: float = 0.3) -> Dict:
    """
    Detect all document elements (figures, tables, text, etc.)
    
    Returns:
        Dictionary with categorized elements
    """
    doc = fitz.open(pdf_path)
    num_pages = len(doc)
    doc.close()
    
    all_elements = {
        'figures': [],
        'tables': [],
        'text': [],
        'headers': [],
        'other': []
    }
    
    for page_num in range(num_pages):
        image = render_pdf_page_to_image(pdf_path, page_num, dpi)
        elements = detect_elements_yolo(image, confidence)
        
        for elem in elements:
            elem['page'] = page_num + 1
            
            if elem['class_id'] == PICTURE_CLASS:
                all_elements['figures'].append(elem)
            elif elem['class_id'] == TABLE_CLASS:
                all_elements['tables'].append(elem)
            elif elem['class_id'] == 7:  # Section-header
                all_elements['headers'].append(elem)
            elif elem['class_id'] == 9:  # Text
                all_elements['text'].append(elem)
            else:
                all_elements['other'].append(elem)
    
    return all_elements


if __name__ == "__main__":
    # Test
    test_pdf = "/Users/terrybot/.openclaw/media/inbound/file_151---04190104-f15f-4514-98d2-16041cf69b35.pdf"
    
    if os.path.exists(test_pdf):
        print(f"Testing YOLO extraction on: {test_pdf}\n")
        
        # Detect all elements
        elements = detect_all_elements(test_pdf, dpi=150, confidence=0.3)
        
        print("Detected elements:")
        for category, items in elements.items():
            print(f"  {category}: {len(items)}")
    else:
        print(f"PDF not found: {test_pdf}")


def split_grid_image_pil(image_b64: str) -> list:
    """Split grid images into sub-images using PIL"""
    import base64
    from io import BytesIO
    from PIL import Image
    import numpy as np
    
    # Decode
    img_data = base64.b64decode(image_b64)
    img = Image.open(BytesIO(img_data))
    img_array = np.array(img)
    
    # Convert to grayscale for analysis
    if len(img_array.shape) == 3:
        gray = np.mean(img_array, axis=2)
    else:
        gray = img_array
    
    h, w = gray.shape
    
    # Find white rows (gaps)
    white_rows = np.where(np.sum(gray > 240, axis=1) < w * 0.1)[0]
    # Find white columns (gaps)
    white_cols = np.where(np.sum(gray > 240, axis=0) < h * 0.1)[0]
    
    # Find continuous regions
    def find_regions(gaps, size):
        if len(gaps) == 0:
            return []
        regions = [0]
        for i in range(len(gaps)-1):
            if gaps[i+1] - gaps[i] > 10:
                regions.append(gaps[i] + 2)
        regions.append(size)
        return sorted(set(regions))
    
    h_cuts = find_regions(list(white_rows), h)
    v_cuts = find_regions(list(white_cols), w)
    
    # Only split if we have a 2x2 or larger grid
    if len(h_cuts) < 3 or len(v_cuts) < 3:
        return None
    
    splits = []
    for i in range(len(h_cuts) - 1):
        for j in range(len(v_cuts) - 1):
            y1, y2 = h_cuts[i], h_cuts[i+1]
            x1, x2 = v_cuts[j], v_cuts[j+1]
            
            if (y2 - y1) < 50 or (x2 - x1) < 50:
                continue
            
            sub = img.crop((x1, y1, x2, y2))
            buf = BytesIO()
            sub.save(buf, format='PNG')
            splits.append(base64.b64encode(buf.getvalue()).decode())
    
    return splits if len(splits) >= 4 else None
