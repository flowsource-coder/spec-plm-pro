from sqlmodel import Session, create_engine, select
import sys
import os

# Add current directory to path
sys.path.append(os.getcwd())

from backend.models import Product

engine = create_engine('sqlite:////Users/terrybot/spec-plm-tool/spec_tool.db')

def update_data():
    with Session(engine) as session:
        product = session.exec(select(Product).where(Product.model_name == "B2M006120Y")).first()
        if not product:
            print("Product not found")
            return

        data = product.data
        
        # Add Thermal Characteristics
        data["Thermal Characteristics"] = [
            {"key": "Thermal Resistance from Junction to Case", "symbol": "R_th(jc)", "typ": "0.16", "unit": "K/W", "isRange": True}
        ]
        
        # Add AC Characteristics
        data["AC Characteristics"] = [
            {"key": "Input Capacitance", "symbol": "C_iss", "conditions": "V_GS=0V, V_DS=800V, f=100kHz, V_AC=25mV", "typ": "15500", "unit": "pF", "isRange": True},
            {"key": "Output Capacitance", "symbol": "C_oss", "conditions": "V_GS=0V, V_DS=800V, f=100kHz, V_AC=25mV", "typ": "410", "unit": "pF", "isRange": True},
            {"key": "Reverse Transfer Capacitance", "symbol": "C_rss", "conditions": "V_GS=0V, V_DS=800V, f=100kHz, V_AC=25mV", "typ": "12", "unit": "pF", "isRange": True},
            {"key": "C_oss Stored Energy", "symbol": "E_oss", "conditions": "V_GS=0V, V_DS=800V, f=100kHz, V_AC=25mV", "typ": "166", "unit": "uJ", "isRange": True},
            {"key": "Effective Output Capacitance, Energy Related", "symbol": "C_O(ER)", "conditions": "V_GS=0V, 0V < V_DS < 800V", "typ": "520", "unit": "pF", "isRange": True},
            {"key": "Effective Output Capacitance, Time Related", "symbol": "C_O(TR)", "conditions": "V_GS=0V, 0V < V_DS < 800V", "typ": "850", "unit": "pF", "isRange": True},
            {"key": "Internal Gate Resistance", "symbol": "R_G(int)", "conditions": "f=1MHz, V_AC=25mV", "typ": "2.2", "unit": "Ohm", "isRange": True}
        ]
        
        # Add Gate Charge Characteristics
        data["Gate Charge Characteristics"] = [
            {"key": "Gate to Source Charge", "symbol": "Q_GS", "conditions": "V_DS=800V, I_D=136A, V_GS=-2/+18V", "typ": "202", "unit": "nC", "isRange": True},
            {"key": "Gate to Drain Charge", "symbol": "Q_GD", "conditions": "V_DS=800V, I_D=136A, V_GS=-2/+18V", "typ": "90", "unit": "nC", "isRange": True},
            {"key": "Total Gate Charge", "symbol": "Q_G", "conditions": "V_DS=800V, I_D=136A, V_GS=-2/+18V", "typ": "614", "unit": "nC", "isRange": True}
        ]
        
        product.data = data
        session.add(product)
        session.commit()
        print("Updated product data with AC and Gate Charge characteristics")

if __name__ == "__main__":
    update_data()
