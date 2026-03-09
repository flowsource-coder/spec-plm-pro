import requests

BASE_URL = "http://127.0.0.1:8000"

def upload_final_structured_spec():
    print("Cleaning database...")
    requests.delete(f"{BASE_URL}/products")

    payload = {
        "model_name": "ATGM150N170HBAMB",
        "status": "RELEASED",
        "data": {
            "Product Summary": [
                { "key": "Product Type", "value": "Half Bridge IGBT Module", "isRange": False },
                { "key": "Voltage Class", "symbol": "V_CES", "value": "1700", "unit": "V", "isRange": False },
                { "key": "Current Rating", "symbol": "I_C", "value": "150", "unit": "A", "isRange": False },
                { "key": "Saturation Voltage", "symbol": "V_CE(sat)", "value": "1.65", "unit": "V", "isRange": False },
                { "key": "Package", "value": "34mm module", "isRange": False }
            ],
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
            "Maximum Ratings (IGBT)": [
                { "key": "Collector-Emitter Voltage", "symbol": "V_CES", "value": "1700", "unit": "V", "isRange": False },
                { "key": "Gate-Emitter Voltage", "symbol": "V_GES", "value": "±20", "unit": "V", "isRange": False },
                { "key": "Continuous Collector Current", "symbol": "I_C", "conditions": "T_C=100°C", "value": "150", "unit": "A", "isRange": False },
                { "key": "Pulse Collector Current", "symbol": "I_CM", "conditions": "t_p=1ms", "value": "300", "unit": "A", "isRange": False },
                { "key": "Junction temperature", "symbol": "T_j", "value": "-40 to 150", "unit": "°C", "isRange": False },
                { "key": "Storage temperature", "symbol": "T_stg", "value": "-40 to 150", "unit": "°C", "isRange": False }
            ],
            "IGBT Electrical Characteristics": [
                { "key": "Collector-Emitter Saturation Voltage", "symbol": "V_CE(sat)", "conditions": "I_C=150A, V_GE=15V, T_j=25°C", "min": "1.65", "typ": "2.20", "unit": "V", "isRange": True },
                { "key": "Collector-Emitter Saturation Voltage", "symbol": "V_CE(sat)", "conditions": "I_C=150A, V_GE=15V, T_j=125°C", "min": "2.0", "typ": "2.6", "unit": "V", "isRange": True },
                { "key": "Gate-Emitter threshold Voltage", "symbol": "V_GE(th)", "conditions": "I_C=1mA, V_CE=V_GE", "min": "5.0", "typ": "6.2", "unit": "V", "isRange": True },
                { "key": "Internal gate resistor", "symbol": "R_Gint", "conditions": "f=1MHz, T_j=25°C", "typ": "4.7", "unit": "Ω", "isRange": True }
            ],
            "Module Information": [
                { "key": "Isolation Voltage", "symbol": "V_ISOL", "conditions": "RMS, f=50Hz, t=1min", "value": "2.5", "unit": "KV", "isRange": False },
                { "key": "Weight", "symbol": "W", "value": "160", "unit": "g", "isRange": False }
            ]
        }
    }

    print("Uploading absolute final spec...")
    res = requests.post(f"{BASE_URL}/products?category_id=1", json=payload)
    if res.status_code == 200:
        p_id = res.json()["id"]
        print(f"Success! Product ID: {p_id}")
        return p_id
    return None

if __name__ == "__main__":
    upload_final_structured_spec()
