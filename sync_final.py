import fitz
import os
import requests

# Re-Sync the data and ensure everything is correct
BASE_URL = "http://127.0.0.1:8000"

def sync_all():
    # 1. Clear
    requests.delete(f"{BASE_URL}/products")
    
    # 2. Upload
    payload = {
        "model_name": "ATGM150N170HBAMB",
        "status": "RELEASED",
        "data": {
            "Product Summary": [
                { "key": "Voltage", "value": "1700V", "isRange": False },
                { "key": "Current", "value": "150A", "isRange": False }
            ]
        }
    }
    res = requests.post(f"{BASE_URL}/products?category_id=1", json=payload)
    p_id = res.json()["id"]
    
    # 3. Upload images
    # We have extracted images in /Users/terrybot/spec-plm-tool/extracted_curves/
    # Page 1 has product photo
    # Page 4 has outline
    # Page 5 has diagram or curves
    
    # Appearance
    with open("/Users/terrybot/spec-plm-tool/extracted_curves/high_res_page_1.png", "rb") as f:
        requests.post(f"{BASE_URL}/products/{p_id}/images?image_type=product&title=Photo", files={"file": f})
        
    # Outline
    with open("/Users/terrybot/spec-plm-tool/extracted_curves/high_res_page_4.png", "rb") as f:
        requests.post(f"{BASE_URL}/products/{p_id}/images?image_type=outline&title=Package", files={"file": f})

    # History
    requests.post(f"{BASE_URL}/products/{p_id}/changelogs", json={"version": "1.0", "date": "2026-02-17", "changes": "Initial Launch"})
    
    return p_id

if __name__ == "__main__":
    sync_all()
