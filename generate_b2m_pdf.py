from sqlmodel import Session, create_engine, select
import sys
import os
from datetime import datetime
from uuid import UUID
from fpdf import FPDF

# Add current directory to path
sys.path.append(os.getcwd())

from backend.models import Product, ProductImage, CompanyInfo, ChangeLog

engine = create_engine('sqlite:////Users/terrybot/spec-plm-tool/spec_tool.db')

class PDF(FPDF):
    def header(self):
        self.set_font("helvetica", "B", 12)
        self.cell(0, 10, getattr(self, 'company_name', 'PLM Pro'), 0, 0, "L")
        if getattr(self, 'logo_path', None):
            try: self.image(self.logo_path, 170, 8, 30)
            except: pass
        self.ln(15)
        self.set_draw_color(79, 70, 229)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)

    def footer(self):
        self.set_y(-25)
        self.set_font("helvetica", "I", 8)
        self.set_text_color(150)
        info = f"{getattr(self, 'company_name', '')} | {getattr(self, 'web', '')} | {getattr(self, 'email', '')}"
        self.cell(0, 10, info, 0, 1, "C")
        self.cell(0, 5, f"Page {self.page_no()}/{{nb}}", 0, 0, "R")

def generate_pdf(product_id_str: str):
    product_id = UUID(product_id_str)
    with Session(engine) as session:
        prod = session.get(Product, product_id)
        company = session.exec(select(CompanyInfo)).first()
        if not prod:
            print("Product not found")
            return

        pdf = PDF()
        pdf.company_name = company.company_name
        pdf.web = company.website
        pdf.email = company.contact_email
        pdf.address = company.address
        pdf.logo_path = company.logo_path if company.logo_path and os.path.exists(company.logo_path) else None
        
        pdf.alias_nb_pages()
        pdf.add_page()
        
        # Title
        pdf.set_font("helvetica", "B", 24)
        pdf.cell(0, 15, prod.model_name, 0, 1, "C")
        pdf.set_font("helvetica", "", 10)
        pdf.cell(0, 5, "SiC MOSFET Technical Datasheet", 0, 1, "C")
        pdf.ln(10)
        
        # Data Sections
        groups = sorted(prod.data.items(), key=lambda x: 0 if "Summary" in x[0] else 1)
        
        for group_name, fields in groups:
            pdf.set_font("helvetica", "B", 12)
            pdf.set_text_color(79, 70, 229)
            pdf.cell(0, 10, group_name, 0, 1, "L")
            pdf.set_text_color(0)
            
            if any(x in group_name.lower() for x in ["features", "applications", "benefits"]):
                pdf.set_font("helvetica", "", 9)
                for f in fields:
                    pdf.cell(5)
                    pdf.cell(0, 6, f"- {f['key']}", 0, 1)
            elif any(x in group_name.lower() for x in ["summary", "ratings", "maximum"]):
                pdf.set_font("helvetica", "B", 8)
                pdf.cell(55, 7, "Parameter", 1)
                pdf.cell(25, 7, "Symbol", 1)
                pdf.cell(55, 7, "Conditions", 1)
                pdf.cell(30, 7, "Value", 1)
                pdf.cell(20, 7, "Unit", 1)
                pdf.ln()
                pdf.set_font("helvetica", "", 8)
                for f in fields:
                    pdf.cell(55, 7, f['key'], 1)
                    pdf.cell(25, 7, f.get('symbol',''), 1)
                    pdf.cell(55, 7, f.get('conditions',''), 1)
                    pdf.cell(30, 7, str(f.get('value','') or f.get('typ','')), 1)
                    pdf.cell(20, 7, f.get('unit',''), 1)
                    pdf.ln()
                
                if "Summary" in group_name:
                    pdf.ln(5)
                    # Visuals for summary page
                    imgs = [i for i in prod.images if i.image_type in ["product", "diagram"]]
                    if imgs:
                        y_before = pdf.get_y()
                        x_pos = 10
                        for i in imgs:
                            try:
                                pdf.image(i.file_path, x=x_pos, y=y_before, w=60)
                                x_pos += 70
                            except: pass
                        pdf.set_y(y_before + 50)
            else:
                pdf.set_font("helvetica", "B", 8)
                pdf.cell(45, 7, "Parameter", 1)
                pdf.cell(25, 7, "Symbol", 1)
                pdf.cell(40, 7, "Conditions", 1)
                pdf.cell(15, 7, "Min", 1, 0, "C")
                pdf.cell(15, 7, "Typ", 1, 0, "C")
                pdf.cell(15, 7, "Max", 1, 0, "C")
                pdf.cell(20, 7, "Unit", 1, 0, "C")
                pdf.ln()
                pdf.set_font("helvetica", "", 8)
                for f in fields:
                    pdf.cell(45, 7, f['key'], 1)
                    pdf.cell(25, 7, f.get('symbol',''), 1)
                    pdf.cell(40, 7, f.get('conditions',''), 1)
                    pdf.cell(15, 7, str(f.get('min','-')), 1, 0, "C")
                    pdf.cell(15, 7, str(f.get('typ', f.get('value','-'))), 1, 0, "C")
                    pdf.cell(15, 7, str(f.get('max','-')), 1, 0, "C")
                    pdf.cell(20, 7, str(f.get('unit','-')), 1, 0, "C")
                    pdf.ln()
            pdf.ln(5)

        # Curves
        curves = [i for i in prod.images if i.image_type == "curve"]
        if curves:
            pdf.add_page()
            pdf.set_font("helvetica", "B", 14)
            pdf.cell(0, 10, "Characteristic Curves", 0, 1, "L")
            for i in curves:
                if pdf.get_y() > 220:
                    pdf.add_page()
                try:
                    pdf.image(i.file_path, x=30, w=150)
                    pdf.ln(5)
                except: pass

        # Outlines
        outlines = [i for i in prod.images if i.image_type == "outline"]
        if outlines:
            pdf.add_page()
            pdf.set_font("helvetica", "B", 14)
            pdf.cell(0, 10, "Package Outline", 0, 1, "L")
            for i in outlines:
                try: pdf.image(i.file_path, x=20, w=160); pdf.ln(5)
                except: pass

        if prod.changelogs:
            pdf.add_page()
            pdf.set_font("helvetica", "B", 14)
            pdf.cell(0, 10, "Revision History", 0, 1, "L")
            pdf.set_font("helvetica", "B", 10)
            pdf.cell(40, 10, "Date", 1)
            pdf.cell(30, 10, "Revision", 1)
            pdf.cell(120, 10, "Changes", 1)
            pdf.ln()
            pdf.set_font("helvetica", "", 10)
            for log in prod.changelogs:
                pdf.cell(40, 10, log.date, 1)
                pdf.cell(30, 10, log.version, 1)
                pdf.multi_cell(120, 10, log.changes, 1)

        output_filename = f"spec_{prod.model_name}_final.pdf"
        output_path = os.path.join("/Users/terrybot/spec-plm-tool/uploads", output_filename)
        os.makedirs("/Users/terrybot/spec-plm-tool/uploads", exist_ok=True)
        pdf.output(output_path)
        print(f"PDF generated: {output_path}")

if __name__ == "__main__":
    generate_pdf("6f38e4aa-963f-42de-acaf-a3be96b0ef25")
