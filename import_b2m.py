from sqlmodel import Session, create_engine, select, delete
import sys
import os
from datetime import datetime
from uuid import uuid4

# Add current directory to path
sys.path.append(os.getcwd())

from backend.models import Product, ProductImage, ChangeLog, Revision

engine = create_engine('sqlite:////Users/terrybot/spec-plm-tool/spec_tool.db')

def import_data():
    with Session(engine) as session:
        # Cleanup old import if exists
        existing = session.exec(select(Product).where(Product.model_name == "B2M006120Y")).first()
        if existing:
            session.exec(delete(ProductImage).where(ProductImage.product_id == existing.id))
            session.exec(delete(ChangeLog).where(ChangeLog.product_id == existing.id))
            session.exec(delete(Revision).where(Revision.product_id == existing.id))
            session.delete(existing)
            session.commit()

        # 1. Create Product
        data = {
            "Product Summary": [
                {"key": "V_DS", "value": "1200", "unit": "V", "isRange": False},
                {"key": "I_D", "value": "258", "unit": "A", "isRange": False},
                {"key": "R_DS(on).typ", "value": "5.5", "unit": "mOhm", "isRange": False},
                {"key": "Package", "value": "TO-247PLUS-4", "isRange": False}
            ],
            "Features": [
                {"key": "Low On-Resistance with High Blocking Voltage"},
                {"key": "Low Capacitance"},
                {"key": "Avalanche Ruggedness"},
                {"key": "Halogen Free, Rohs Compliant"}
            ],
            "Benefits": [
                {"key": "High Frequency Operation"},
                {"key": "Enabling Higher Switching Frequency"},
                {"key": "Increased Power Density"},
                {"key": "Reduction of Heat Sink Requirements"}
            ],
            "Typical Applications": [
                {"key": "Switch Mode Power Supplies (SMPS)"},
                {"key": "Power Inverter & Solar Inverter"},
                {"key": "Motor Drivers & EV Charging Station"},
                {"key": "DC/DC Converter"}
            ],
            "Maximum Ratings": [
                {"key": "Drain-Source Voltage", "symbol": "V_DSmax", "conditions": "V_GS=0V, I_D=100uA", "value": "1200", "unit": "V", "isRange": False},
                {"key": "Gate-Source Voltage", "symbol": "V_GSmax", "value": "-4/21", "unit": "V", "isRange": False},
                {"key": "Recommend Gate-Source Voltage", "symbol": "V_GSop", "value": "-2/18", "unit": "V", "isRange": False},
                {"key": "Continuous Drain Current", "symbol": "I_D", "conditions": "V_GS=18V, T_C=25degC", "value": "258", "unit": "A", "isRange": False},
                {"key": "Continuous Drain Current", "symbol": "I_D", "conditions": "V_GS=18V, T_C=100degC", "value": "182", "unit": "A", "isRange": False},
                {"key": "Pulsed Drain Current", "symbol": "I_D,pulse", "conditions": "Pulse with t_p limited by T_jmax", "value": "552", "unit": "A", "isRange": False},
                {"key": "Power Dissipation", "symbol": "P_tot", "conditions": "T_C=25degC, T_j=175degC", "value": "937", "unit": "W", "isRange": False},
                {"key": "Operating Junction Temperature", "symbol": "T_j", "value": "-40~175", "unit": "degC", "isRange": False},
                {"key": "Storage Temperature", "symbol": "T_stg", "value": "-40~175", "unit": "degC", "isRange": False},
                {"key": "TO-247 mounting torque", "symbol": "M_d", "conditions": "M3 Screw", "value": "0.7", "unit": "N.m", "isRange": False}
            ],
            "Static Characteristics": [
                {"key": "Drain-Source Breakdown Voltage", "symbol": "V_(BR)DSS", "conditions": "V_GS=0V, I_D=30mA", "min": "1200", "unit": "V", "isRange": True},
                {"key": "Gate Threshold Voltage", "symbol": "V_GS(th)", "conditions": "V_GS=V_DS, I_D=72.8mA", "min": "2.8", "typ": "3.8", "max": "4.8", "unit": "V", "isRange": True},
                {"key": "Gate Threshold Voltage", "symbol": "V_GS(th)", "conditions": "V_GS=V_DS, I_D=72.8mA, T_j=175degC", "typ": "3", "unit": "V", "isRange": True},
                {"key": "Gate-Source Leakage Current", "symbol": "I_GSS", "conditions": "V_GS=18V, V_DS=0V", "max": "100", "unit": "nA", "isRange": True},
                {"key": "Zero Gate Voltage Drain Current", "symbol": "I_DSS", "conditions": "V_DS=1200V, V_GS=0V", "typ": "2", "max": "160", "unit": "uA", "isRange": True},
                {"key": "Zero Gate Voltage Drain Current", "symbol": "I_DSS", "conditions": "V_DS=1200V, V_GS=0V, T_j=175degC", "typ": "20", "max": "1000", "unit": "uA", "isRange": True},
                {"key": "Drain-Source On-State Resistance", "symbol": "R_DS(on)", "conditions": "V_GS=18V, I_D=136A", "typ": "5.5", "max": "8", "unit": "mOhm", "isRange": True},
                {"key": "Drain-Source On-State Resistance", "symbol": "R_DS(on)", "conditions": "V_GS=18V, I_D=136A, T_j=175degC", "typ": "13", "unit": "mOhm", "isRange": True},
                {"key": "Drain-Source On-State Resistance", "symbol": "R_DS(on)", "conditions": "V_GS=15V, I_D=136A", "typ": "7", "unit": "mOhm", "isRange": True},
                {"key": "Transconductance", "symbol": "g_fs", "conditions": "V_DS=10V, I_D=136A", "typ": "87", "unit": "S", "isRange": True}
            ],
            "Thermal Characteristics": [
                {"key": "Thermal Resistance from Junction to Case", "symbol": "R_th(jc)", "typ": "0.16", "unit": "K/W", "isRange": True}
            ],
            "AC Characteristics": [
                {"key": "Input Capacitance", "symbol": "C_iss", "conditions": "V_GS=0V, V_DS=800V, f=100kHz, V_AC=25mV", "typ": "15500", "unit": "pF", "isRange": True},
                {"key": "Output Capacitance", "symbol": "C_oss", "conditions": "V_GS=0V, V_DS=800V, f=100kHz, V_AC=25mV", "typ": "410", "unit": "pF", "isRange": True},
                {"key": "Reverse Transfer Capacitance", "symbol": "C_rss", "conditions": "V_GS=0V, V_DS=800V, f=100kHz, V_AC=25mV", "typ": "12", "unit": "pF", "isRange": True},
                {"key": "C_oss Stored Energy", "symbol": "E_oss", "conditions": "V_GS=0V, V_DS=800V, f=100kHz, V_AC=25mV", "typ": "166", "unit": "uJ", "isRange": True},
                {"key": "Effective Output Capacitance, Energy Related", "symbol": "C_O(ER)", "conditions": "V_GS=0V, 0V < V_DS < 800V", "typ": "520", "unit": "pF", "isRange": True},
                {"key": "Effective Output Capacitance, Time Related", "symbol": "C_O(TR)", "conditions": "V_GS=0V, 0V < V_DS < 800V", "typ": "850", "unit": "pF", "isRange": True},
                {"key": "Internal Gate Resistance", "symbol": "R_G(int)", "conditions": "f=1MHz, V_AC=25mV", "typ": "2.2", "unit": "Ohm", "isRange": True}
            ],
            "Gate Charge Characteristics": [
                {"key": "Gate to Source Charge", "symbol": "Q_GS", "conditions": "V_DS=800V, I_D=136A, V_GS=-2/+18V", "typ": "202", "unit": "nC", "isRange": True},
                {"key": "Gate to Drain Charge", "symbol": "Q_GD", "conditions": "V_DS=800V, I_D=136A, V_GS=-2/+18V", "typ": "90", "unit": "nC", "isRange": True},
                {"key": "Total Gate Charge", "symbol": "Q_G", "conditions": "V_DS=800V, I_D=136A, V_GS=-2/+18V", "typ": "614", "unit": "nC", "isRange": True}
            ]
        }

        product = Product(
            model_name="B2M006120Y",
            category_id=2, # SiC MOSFET
            status="PUBLISHED",
            current_version="v0.1",
            data=data
        )
        session.add(product)
        session.commit()
        session.refresh(product)

        # 2. Add Images
        img_dir = "/Users/terrybot/spec-plm-tool/extracted_basic/images"
        curve_dir = "/Users/terrybot/spec-plm-tool/extracted_basic/images/curves"
        
        imgs = [
            ProductImage(product_id=product.id, title="Product Image", file_path=os.path.join(img_dir, "product.png"), image_type="product"),
            ProductImage(product_id=product.id, title="Circuit Diagram", file_path=os.path.join(img_dir, "diagram.png"), image_type="diagram"),
            ProductImage(product_id=product.id, title="Package Outline", file_path=os.path.join(img_dir, "outline.png"), image_type="outline")
        ]
        
        if os.path.exists(curve_dir):
            curve_files = sorted([f for f in os.listdir(curve_dir) if f.endswith(".png")])
            for i, filename in enumerate(curve_files):
                imgs.append(ProductImage(product_id=product.id, title=f"Curve {i+1}", file_path=os.path.join(curve_dir, filename), image_type="curve"))
        
        session.add_all(imgs)

        # 3. Add Changelog
        session.add_all([
            ChangeLog(product_id=product.id, version="v0.0", date="2024-07-03", changes="Draft datasheet created."),
            ChangeLog(product_id=product.id, version="v0.1", date="2024-07-09", changes="Updated.")
        ])

        session.commit()
        print(f"Re-imported B2M006120Y with ID: {product.id}")

if __name__ == "__main__":
    import_data()
