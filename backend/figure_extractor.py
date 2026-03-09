"""
Figure/Chart Extraction from PDF Documents
Uses PyMuPDF to extract embedded images, filters duplicates and small images
"""

import os
import tempfile
import base64
import hashlib
from typing import List, Dict
import fitz  # PyMuPDF


def extract_unique_images_from_pdf(pdf_path: str, min_width: int = 200, min_height: int = 100,
                                    min_size: int = 5000) -> List[Dict]:
    """
    Extract unique images from PDF using PyMuPDF
    
    Filters out:
    - Duplicate images (same content)
    - Small images (icons, logos)
    - Very large images (full page captures)
    
    Args:
        pdf_path: Path to PDF file
        min_width: Minimum image width
        min_height: Minimum image height
        min_size: Minimum image size in bytes
    
    Returns:
        List of extracted figure info
    """
    doc = fitz.open(pdf_path)
    num_pages = len(doc)
    
    seen_hashes = set()
    figures = []
    
    print(f"Extracting images from {num_pages} pages...")
    
    for page_num in range(num_pages):
        page = doc[page_num]
        images = page.get_images()
        
        for img_idx, img in enumerate(images):
            xref = img[0]
            base_image = doc.extract_image(xref)
            
            width = base_image['width']
            height = base_image['height']
            ext = base_image['ext']
            img_bytes = base_image['image']
            img_size = len(img_bytes)
            
            # Filter by size
            if img_size < min_size:
                continue
            
            # Filter by dimensions
            if width < min_width or height < min_height:
                continue
            
            # Skip very large images (likely full page captures)
            if width > 2000 and height > 2000:
                continue
            
            # Check for duplicates using hash
            img_hash = hashlib.md5(img_bytes).hexdigest()
            if img_hash in seen_hashes:
                continue
            
            seen_hashes.add(img_hash)
            
            # Determine image type based on dimensions/aspect ratio
            aspect_ratio = width / height if height > 0 else 0
            
            # Wide images (more wide than tall) are likely charts/curves
            if aspect_ratio > 1.5:
                img_type = "curve"
            # Square-ish images are likely diagrams
            elif 0.5 < aspect_ratio < 1.5:
                img_type = "diagram"
            else:
                img_type = "image"
            
            # Create figure info
            fig_info = {
                'page': page_num + 1,
                'img_index': img_idx,
                'width': width,
                'height': height,
                'type': img_type,
                'size': img_size,
                'format': ext,
                'hash': img_hash
            }
            
            # Save to file
            with tempfile.NamedTemporaryFile(suffix=f'.{ext}', delete=False) as tmp:
                tmp.write(img_bytes)
                tmp_path = tmp.name
            
            fig_info['temp_path'] = tmp_path
            
            # Convert to base64
            fig_info['image_b64'] = base64.b64encode(img_bytes).decode('utf-8')
            
            figures.append(fig_info)
            print(f"  Page {page_num + 1}: {width}x{height} {ext} ({img_size} bytes) - {img_type}")
    
    doc.close()
    
    print(f"\nTotal unique figures: {len(figures)}")
    return figures


def extract_figures_by_type(figures: List[Dict]) -> Dict[str, List[Dict]]:
    """Group figures by type"""
    result = {
        'curves': [],
        'diagrams': [],
        'images': []
    }
    
    for fig in figures:
        if fig['type'] == 'curve':
            result['curves'].append(fig)
        elif fig['type'] == 'diagram':
            result['diagrams'].append(fig)
        else:
            result['images'].append(fig)
    
    return result


if __name__ == "__main__":
    test_pdf = "/Users/terrybot/.openclaw/media/inbound/file_151---04190104-f15f-4514-98d2-16041cf69b35.pdf"
    
    if os.path.exists(test_pdf):
        print(f"Testing on: {test_pdf}\n")
        figures = extract_unique_images_from_pdf(test_pdf)
        
        print(f"\n--- Summary ---")
        by_type = extract_figures_by_type(figures)
        print(f"Curves: {len(by_type['curves'])}")
        print(f"Diagrams: {len(by_type['diagrams'])}")
        print(f"Images: {len(by_type['images'])}")
    else:
        print(f"PDF not found: {test_pdf}")
