import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def upload_full_spec():
    # 1. Delete old data
    print("Deleting old data...")
    requests.delete(f"{BASE_URL}/products")

    # 2. Get Category ID (assuming IGBT Module is ID 1)
    # We'll just use category_id=1 as per previous runs
    category_id = 1

    # 3. Define Full Structured Data
    payload = {
        "model_name": "ATGM150N170HBAMB",
        "status": "DRAFT",
        "data": {
            "Features": [
                { "key": "Low losses 1700V IGBT module" },
                { "key": "Low inductive design" },
                { "key": "T_jmax = 150°C" },
                { "key": "34mm half bridge module" },
                { "key": "Cu base plate" }
            ],
            "Typical Applications": [
                { "key": "Welder" },
                { "key": "Inverter" },
                { "key": "UPS / Solar" },
                { "key": "Transportation" }
            ],
            "Product Summary": [
                { "key": "Product Type", "value": "ATGM150N170HBAMB" },
                { "key": "V_CES", "value": "1700V" },
                { "key": "I_C", "value": "150A" },
                { "key": "V_CE(sat)", "value": "1.65V" },
                { "key": "Package", "value": "34mm module" }
            ],
            "Maximum Ratings (IGBT)": [
                { "key": "Collector-Emitter Voltage", "symbol": "V_CES", "value": "1700", "unit": "V" },
                { "key": "Gate-Emitter Voltage", "symbol": "V_GES", "value": "±20", "unit": "V" },
                { "key": "Continuous Collector Current", "symbol": "I_C", "conditions": "T_C=100°C", "value": "150", "unit": "A" },
                { "key": "Pulse Collector Current", "symbol": "I_CM", "conditions": "t_p=1ms", "value": "300", "unit": "A" },
                { "key": "Junction temperature", "symbol": "T_j", "value": "-40 to 150", "unit": "°C" },
                { "key": "Storage temperature", "symbol": "T_stg", "value": "-40 to 150", "unit": "°C" }
            ],
            "Maximum Ratings (Diode)": [
                { "key": "Peak Repetitive Reverse Voltage", "symbol": "V_RRM", "value": "1700", "unit": "V" },
                { "key": "Diode forward Current", "symbol": "I_F", "conditions": "T_C=100°C", "value": "150", "unit": "A" },
                { "key": "Repetitive peak forward Current", "symbol": "I_FRM", "conditions": "t_p=1ms", "value": "300", "unit": "A" }
            ],
            "Module information": [
                { "key": "Isolation Voltage", "conditions": "RMS, f=50Hz, t=1min", "value": "2.5", "unit": "KV" },
                { "key": "Weight", "value": "160", "unit": "g" }
            ],
            "IGBT Electrical characteristics": [
                { "key": "Saturation Voltage", "symbol": "V_CE(sat)", "conditions": "I_C=150A, V_GE=15V, T_j=25°C", "min": "1.65", "typ": "2.20", "max": "", "unit": "V", "isRange": True },
                { "key": "Saturation Voltage (High Temp)", "symbol": "V_CE(sat)", "conditions": "I_C=150A, V_GE=15V, T_j=125°C", "min": "2.0", "typ": "2.6", "max": "", "unit": "V", "isRange": True },
                { "key": "Threshold Voltage", "symbol": "V_GE(th)", "conditions": "I_C=1mA, V_CE=V_GE", "min": "5.0", "typ": "6.2", "max": "", "unit": "V", "isRange": True },
                { "key": "Internal gate resistor", "symbol": "R_Gint", "conditions": "f=1MHz, V_pp=1V, T_j=25°C", "min": "", "typ": "4.7", "max": "", "unit": "Ω", "isRange": True }
            ],
            "Freewheeling Diode Electrical characteristics": [
                { "key": "Diode Forward Voltage", "symbol": "V_F", "conditions": "I_F=150A, V_GE=0V, T_j=25°C", "min": "2.4", "typ": "3.0", "max": "", "unit": "V", "isRange": True },
                { "key": "Diode Forward Voltage (High Temp)", "symbol": "V_F", "conditions": "I_F=150A, V_GE=0V, T_j=125°C", "min": "", "typ": "1.7", "max": "", "unit": "V", "isRange": True }
            ]
        }
    }

    print("Uploading full spec...")
    res = requests.post(f"{BASE_URL}/products?category_id={category_id}", json=payload)
    if res.status_code == 200:
        product_id = res.json()["id"]
        print(f"Product created with ID: {product_id}")
        
        # 4. Generate Doc
        print("Generating Docx...")
        gen_res = requests.post(f"{BASE_URL}/products/{product_id}/generate")
        if gen_res.status_code == 200:
            print(f"Success! Path: {gen_res.json()['path']}")
        else:
            print(f"Generation failed: {gen_res.text}")
    else:
        print(f"Upload failed: {res.text}")

if __name__ == "__main__":
    upload_full_spec()
