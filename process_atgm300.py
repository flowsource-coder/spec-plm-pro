from PIL import Image
import requests
import os

BASE_URL = "http://127.0.0.1:8000"
IMAGE_PATH = "/Users/terrybot/.openclaw/media/inbound/file_6---16dfecca-5b62-4c42-b673-027da7c152c0.jpg"
OUTPUT_DIR = "/Users/terrybot/spec-plm-tool/extracted_curves"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def process_and_upload():
    # 1. Clear existing data
    requests.delete(f"{BASE_URL}/products")

    # 2. Define data for ATGM300N170HBAMP
    payload = {
        "model_name": "ATGM300N170HBAMP",
        "status": "RELEASED",
        "data": {
            "Product Summary": [
                { "key": "Product Type", "value": "1700V 300A 62mm IGBT Module", "isRange": False },
                { "key": "V_CES", "value": "1700V", "isRange": False },
                { "key": "I_C", "value": "300A", "isRange": False },
                { "key": "Package", "value": "62mm module", "isRange": False }
            ],
            "Diode, Inverter Maximum Rated Values": [
                { "key": "Repetitive peak reverse voltage", "symbol": "V_RRM", "conditions": "T_vj=25°C", "value": "1700", "unit": "V" },
                { "key": "Continuous DC forward current", "symbol": "I_F", "value": "300", "unit": "A" },
                { "key": "Repetitive peak forward current", "symbol": "I_FRM", "conditions": "t_p=1ms", "value": "600", "unit": "A" }
            ],
            "Diode, Inverter Characteristic value": [
                { "key": "Forward voltage", "symbol": "V_F", "conditions": "I_F=300A, V_GE=0V, T_vj=25°C", "typ": "2.00", "unit": "V", "isRange": True },
                { "key": "Forward voltage", "symbol": "V_F", "conditions": "I_F=300A, V_GE=0V, T_vj=125°C", "typ": "1.75", "unit": "V", "isRange": True },
                { "key": "Forward voltage", "symbol": "V_F", "conditions": "I_F=300A, V_GE=0V, T_vj=150°C", "typ": "1.70", "unit": "V", "isRange": True }
            ],
            "Module Characteristic value": [
                { "key": "Isolation Voltage", "symbol": "V_ISOL", "conditions": "RMS, f=50HZ, 1min", "value": "3400", "unit": "V" },
                { "key": "Stray inductance module", "symbol": "L_sCE", "typ": "20", "unit": "nH", "isRange": True },
                { "key": "Operation Junction Temperature", "symbol": "T_vjop", "value": "-40 to 150", "unit": "°C" },
                { "key": "Storage Temperature Range", "symbol": "T_stg", "value": "-40 to 125", "unit": "°C" },
                { "key": "Mounting Torque", "symbol": "M", "conditions": "Screw M5", "value": "3 to 6", "unit": "N.m" },
                { "key": "Weight of Module", "symbol": "G", "typ": "340", "unit": "g", "isRange": True }
            ]
        }
    }

    print("Uploading ATGM300N170HBAMP data...")
    res = requests.post(f"{BASE_URL}/products?category_id=1", json=payload)
    if res.status_code != 200:
        print(f"Failed to upload: {res.text}")
        return
    
    product_id = res.json()["id"]
    print(f"Product Created: {product_id}")

    # 3. Crop Figures from screenshot
    # Image size is roughly 600x800 based on previous metadata
    img = Image.open(IMAGE_PATH)
    w, h = img.size
    
    # Estimate crop areas for Fig 1 and Fig 2
    # They are in the bottom half
    # Fig 1 (Left): roughly [left=0.1w, top=0.5h, right=0.5w, bottom=0.85h]
    # Fig 2 (Right): roughly [left=0.5w, top=0.5h, right=0.9w, bottom=0.85h]
    
    fig1 = img.crop((int(0.05 * w), int(0.5 * h), int(0.48 * w), int(0.88 * h)))
    fig2 = img.crop((int(0.52 * w), int(0.5 * h), int(0.95 * w), int(0.88 * h)))
    
    fig1_path = os.path.join(OUTPUT_DIR, "fig1_output_characteristic.png")
    fig2_path = os.path.join(OUTPUT_DIR, "fig2_output_characteristic.png")
    
    fig1.save(fig1_path)
    fig2.save(fig2_path)
    
    # 4. Upload Images to Product
    print("Uploading Figure 1...")
    with open(fig1_path, "rb") as f:
        requests.post(f"{BASE_URL}/products/{product_id}/images?title=Figure%201%20Output%20characteristic%20IGBT", files={"file": f})

    print("Uploading Figure 2...")
    with open(fig2_path, "rb") as f:
        requests.post(f"{BASE_URL}/products/{product_id}/images?title=Figure%202%20Output%20characteristic%20IGBT", files={"file": f})

    # 5. Generate Word
    print("Generating Spec...")
    requests.post(f"{BASE_URL}/products/{product_id}/generate")
    print("Done.")

if __name__ == "__main__":
    process_and_upload()
