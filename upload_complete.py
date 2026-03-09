import requests

BASE_URL = "http://127.0.0.1:8000"

def upload_truly_complete_spec():
    print("Purging database...")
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
                { "key": "Internal gate resistor", "symbol": "R_Gint", "conditions": "f=1MHz, T_j=25°C", "typ": "4.7", "unit": "Ohm", "isRange": True },
                { "key": "Input Capacitance", "symbol": "C_ies", "conditions": "V_CE=25V, V_GE=0V, f=1MHz", "typ": "TBD", "unit": "nF", "isRange": True },
                { "key": "Collector-Emitter Cut-off Current", "symbol": "I_CES", "conditions": "V_CE=1700V, V_GE=0V, T_j=25°C", "typ": "1", "unit": "mA", "isRange": True },
                { "key": "Gate-Emitter Leakage Current", "symbol": "I_GES", "conditions": "V_CE=20V, V_GE=0V, T_j=25°C", "typ": "10", "unit": "uA", "isRange": True }
            ],
            "Freewheeling Diode Characteristics": [
                { "key": "Diode Forward Voltage", "symbol": "V_F", "conditions": "I_F=150A, V_GE=0V, T_j=25°C", "min": "2.4", "typ": "3.0", "unit": "V", "isRange": True },
                { "key": "Diode Forward Voltage", "symbol": "V_F", "conditions": "I_F=150A, V_GE=0V, T_j=125°C", "typ": "1.7", "unit": "V", "isRange": True },
                { "key": "Thermal Resistance, Junction to Case", "symbol": "R_th(j-c)", "conditions": "per diode", "typ": "TBD", "unit": "°C/W", "isRange": True }
            ]
        }
    }

    print("Uploading complete spec...")
    res = requests.post(f"{BASE_URL}/products?category_id=1", json=payload)
    p_id = res.json()["id"]

    # Re-upload visual assets
    print("Uploading visuals...")
    # Photo
    with open("/Users/terrybot/spec-plm-tool/extracted_curves/high_res_page_1.png", "rb") as f:
        requests.post(f"{BASE_URL}/products/{p_id}/images?image_type=product&title=Appearance", files={"file": f})
    # Outline
    with open("/Users/terrybot/spec-plm-tool/extracted_curves/high_res_page_4.png", "rb") as f:
        requests.post(f"{BASE_URL}/products/{p_id}/images?image_type=outline&title=Dimensions", files={"file": f})
    # Curves (All 4)
    curves = ["file_7---737e6886-8093-48be-9c22-d5c2df75af77.jpg", "file_8---6f495e5e-4534-4f75-9338-e0d5d8398b13.jpg", "file_9---6d98d71f-9b77-4d56-84c7-5967fcf70cd3.jpg", "file_10---0f22db1d-e4f9-4286-b854-0062fa5c69dc.jpg"]
    for i, c in enumerate(curves):
        with open(f"/Users/terrybot/.openclaw/media/inbound/{c}", "rb") as f:
            requests.post(f"{BASE_URL}/products/{p_id}/images?image_type=curve&title=Figure {i+1}", files={"file": f})

    # History
    requests.post(f"{BASE_URL}/products/{p_id}/changelogs", json={"version": "1.0", "date": "2026-02-17", "changes": "Initial version with full parameters and curves."})

    print("Generation complete.")

if __name__ == "__main__":
    upload_truly_complete_spec()
