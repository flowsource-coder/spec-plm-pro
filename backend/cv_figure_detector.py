"""
Computer Vision-based Figure Detection for PDF Documents
Uses multiple detection methods to find figures/charts in rendered PDF pages
"""

import os
import tempfile
import base64
from typing import List, Dict
import fitz  # PyMuPDF
from PIL import Image
import numpy as np
import cv2


def render_pdf_page_to_image(pdf_path: str, page_num: int, dpi: int = 200) -> tuple:
    """Render a PDF page to image"""
    doc = fitz.open(pdf_path)
    page = doc[page_num]
    zoom = dpi / 72
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    doc.close()
    return img, zoom


def detect_content_regions(image: Image.Image) -> List[Dict]:
    """
    Detect content regions using multiple methods
    """
    img_array = np.array(image)
    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    height, width = gray.shape
    
    regions = []
    
    # Method 1: Adaptive threshold for content detection
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    thresh = cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                   cv2.THRESH_BINARY_INV, 11, 2)
    
    # Find contours
    contours, _ = cv2.findContours(thresh, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    
    for contour in contours:
        area = cv2.contourArea(contour)
        x, y, w, h = cv2.boundingRect(contour)
        
        # Skip very small or very large regions
        if area < 30000 or area > width * height * 0.9:
            continue
        
        # Skip if it's likely a full page of text (aspect ratio close to page)
        page_ratio = width / height
        region_ratio = w / h if h > 0 else 0
        if abs(region_ratio - page_ratio) < 0.1 and area > width * height * 0.7:
            continue
        
        # For datasheets, figures are typically:
        # - Wider than tall or roughly square
        # - Not too tall
        if h > height * 0.7:
            continue
            
        regions.append({
            'bbox': [x, y, x + w, y + h],
            'area': area,
            'method': 'adaptive'
        })
    
    # Method 2: Look for lines (axes in charts)
    edges = cv2.Canny(gray, 50, 150)
    lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=100, minLineLength=50, maxLineGap=10)
    
    if lines is not None:
        # Group lines that are close together (likely axes)
        line_groups = []
        for line in lines[:50]:  # Limit to first 50 lines
            x1, y1, x2, y2 = line[0]
            # Check if horizontal or vertical
            if abs(y1 - y2) < 20 or abs(x1 - x2) < 20:
                line_groups.append((min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)))
        
        # Merge overlapping line regions
        if len(line_groups) > 5:  # Multiple lines suggest a chart
            min_x = min(g[0] for g in line_groups)
            min_y = min(g[1] for g in line_groups)
            max_x = max(g[2] for g in line_groups)
            max_y = max(g[3] for g in line_groups)
            
            # Add padding to create chart region
            pad = 20
            chart_bbox = [max(0, min_x - pad), max(0, min_y - pad), 
                         min(width, max_x + pad), min(height, max_y + pad)]
            
            # Check if this region is substantially different from existing regions
            for reg in regions:
                rx1, ry1, rx2, ry2 = reg['bbox']
                # Check overlap
                if not (chart_bbox[2] < rx1 or chart_bbox[0] > rx2 or 
                        chart_bbox[3] < ry1 or chart_bbox[1] > ry2):
                    continue  # Overlaps with existing region
            
            if (chart_bbox[2] - chart_bbox[0]) > 100 and (chart_bbox[3] - chart_bbox[1]) > 50:
                regions.append({
                    'bbox': chart_bbox,
                    'area': (chart_bbox[2]-chart_bbox[0]) * (chart_bbox[3]-chart_bbox[1]),
                    'method': 'lines'
                })
    
    # Method 3: Look for high-saturation regions (colored charts)
    hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
    saturation = hsv[:,:,1]
    _, sat_mask = cv2.threshold(saturation, 25, 255, cv2.THRESH_BINARY)
    
    sat_contours, _ = cv2.findContours(sat_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    for contour in sat_contours:
        area = cv2.contourArea(contour)
        if area > 20000:
            x, y, w, h = cv2.boundingRect(contour)
            
            # Skip very large regions
            if h > height * 0.5:
                continue
            
            regions.append({
                'bbox': [x, y, x + w, y + h],
                'area': area,
                'method': 'color'
            })
    
    # Remove duplicates and overlapping regions
    regions = merge_overlapping_regions(regions, width, height)
    
    return regions


def merge_overlapping_regions(regions: List[Dict], img_width: int, img_height: int) -> List[Dict]:
    """Merge overlapping regions"""
    if not regions:
        return []
    
    # Sort by area (largest first)
    regions.sort(key=lambda x: x['area'], reverse=True)
    
    merged = []
    used = set()
    
    for i, reg in enumerate(regions):
        if i in used:
            continue
            
        current = reg.copy()
        current['merged'] = [i]
        
        for j, other in enumerate(regions[i+1:], i+1):
            if j in used:
                continue
            
            # Check overlap
            if regions_overlap(current['bbox'], other['bbox']):
                # Merge
                x1 = min(current['bbox'][0], other['bbox'][0])
                y1 = min(current['bbox'][1], other['bbox'][1])
                x2 = max(current['bbox'][2], other['bbox'][2])
                y2 = max(current['bbox'][3], other['bbox'][3])
                current['bbox'] = [x1, y1, x2, y2]
                current['area'] = (x2 - x1) * (y2 - y1)
                current['method'] = 'merged'
                used.add(j)
        
        merged.append(current)
        used.add(i)
    
    return merged


def regions_overlap(bbox1: List, bbox2: List) -> bool:
    """Check if two bounding boxes overlap"""
    return not (bbox1[2] < bbox2[0] or bbox1[0] > bbox2[2] or 
                bbox1[3] < bbox2[1] or bbox1[1] > bbox2[3])


def crop_figure(image: Image.Image, bbox: List[float], padding: int = 10) -> Image.Image:
    """Crop region from image"""
    x1, y1, x2, y2 = [int(coord) for coord in bbox]
    x1 = max(0, x1 - padding)
    y1 = max(0, y1 - padding)
    x2 = min(image.width, x2 + padding)
    y2 = min(image.height, y2 + padding)
    return image.crop((x1, y1, x2, y2))


def extract_figures_from_pdf(pdf_path: str, output_dir: str = None, dpi: int = 200) -> List[Dict]:
    """Extract figures from PDF"""
    if output_dir is None:
        output_dir = tempfile.mkdtemp()
    
    os.makedirs(output_dir, exist_ok=True)
    
    doc = fitz.open(pdf_path)
    num_pages = len(doc)
    doc.close()
    
    all_figures = []
    
    print(f"Processing {num_pages} pages...")
    
    for page_num in range(num_pages):
        print(f"  Page {page_num + 1}...", end=" ")
        
        image, _ = render_pdf_page_to_image(pdf_path, page_num, dpi)
        regions = detect_content_regions(image)
        
        print(f"Found {len(regions)} regions")
        
        for idx, reg in enumerate(regions):
            cropped = crop_figure(image, reg['bbox'])
            
            # Skip if too small
            if cropped.width < 150 or cropped.height < 80:
                continue
            
            # Save
            output_path = os.path.join(output_dir, f"page{page_num + 1}_fig{idx + 1}.png")
            cropped.save(output_path, "PNG", quality=95)
            
            # Base64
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
                'width': cropped.width,
                'height': cropped.height,
                'method': reg.get('method', 'unknown')
            })
    
    print(f"Total: {len(all_figures)} figures")
    return all_figures


if __name__ == "__main__":
    test_pdf = "/Users/terrybot/.openclaw/media/inbound/file_151---04190104-f15f-4514-98d2-16041cf69b35.pdf"
    
    if os.path.exists(test_pdf):
        print(f"Testing on: {test_pdf}")
        figures = extract_figures_from_pdf(test_pdf, dpi=200)
        print(f"\nExtracted {len(figures)} figures:")
        for f in figures:
            print(f"  Page {f['page']}: {f['width']}x{f['height']} ({f['method']})")
    else:
        print(f"PDF not found: {test_pdf}")
