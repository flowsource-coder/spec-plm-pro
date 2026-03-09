from sqlmodel import Session, create_engine, select
import sys
import os
from datetime import datetime
from uuid import UUID
from fpdf import FPDF
from fpdf.enums import XPos, YPos

# Add current directory to path
sys.path.append(os.getcwd())

from backend.models import Product, ProductImage, CompanyInfo, ChangeLog

engine = create_engine('sqlite:////Users/terrybot/spec-plm-tool/spec_tool.db')

class PDF(FPDF):
    def header(self):
        self.set_font("helvetica", "B", 12)
        self.cell(0, 10, getattr(self, 'company_name', 'PLM Pro'), new_x=XPos.RIGHT, new_y=YPos.TOP, align="L")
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
        self.cell(0, 10, info, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
        self.cell(0, 5, f"Page {self.page_no()}/{{nb}}", new_x=XPos.RIGHT, new_y=YPos.TOP, align="R")

    def write_subscript(self, text, size=8):
        """Helper to render subscripts like V_DS or V_GS(th)"""
        if not text: return
        parts = text.split('_')
        self.set_font("helvetica", "", size)
        self.write(h=5, text=parts[0])
        for part in parts[1:]:
            curr_y = self.get_y()
            self.set_font_size(size * 0.7)
            # Offset down slightly
            self.set_y(curr_y + 1.2)
            # Check if there's text after a closing parenthesis for cases like V_GS(th)
            self.write(h=5, text=part)
            self.set_y(curr_y)
            self.set_font_size(size)

def generate_pdf(product_id_str: str):
    product_id = UUID(product_id_str)
    with Session(engine) as session:
        prod = session.get(Product, product_id)
        company = session.exec(select(CompanyInfo)).first()
        if not prod: return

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
        pdf.cell(0, 15, prod.model_name, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
        pdf.set_font("helvetica", "", 10)
        pdf.cell(0, 5, "SiC MOSFET Technical Datasheet", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
        pdf.ln(10)
        
        # Product Summary - Special Horizontal Layout (No Condition)
        if "Product Summary" in prod.data:
            fields = prod.data["Product Summary"]
            pdf.set_font("helvetica", "B", 12)
            pdf.set_text_color(79, 70, 229)
            pdf.cell(0, 10, "Product Summary", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
            pdf.set_text_color(0)
            
            # Horizontal table
            col_width = 190 / len(fields)
            pdf.set_font("helvetica", "B", 9)
            for f in fields:
                # Use subscript for keys like V_DS in summary
                curr_x, curr_y = pdf.get_x(), pdf.get_y()
                pdf.rect(curr_x, curr_y, col_width, 7)
                pdf.set_xy(curr_x, curr_y + 1)
                # Note: keys in summary might have subscripts now
                pdf.write_subscript(f['key'], 9) 
                pdf.set_xy(curr_x + col_width, curr_y)

            pdf.ln(7)
            pdf.set_font("helvetica", "", 10)
            for f in fields:
                val_str = f"{f.get('value', f.get('typ',''))} {f.get('unit','')}"
                pdf.cell(col_width, 10, val_str, 1, 0, "C")
            pdf.ln(15)

            # Header images (Product + Diagram)
            imgs = [i for i in prod.images if i.image_type in ["product", "diagram"]]
            if imgs:
                y_pos = pdf.get_y()
                x_pos = 15
                for i in imgs:
                    try:
                        pdf.image(i.file_path, x=x_pos, y=y_pos, h=45)
                        x_pos += 85
                    except: pass
                pdf.set_y(y_pos + 50)

        # Other Sections
        for group_name, fields in prod.data.items():
            if group_name == "Product Summary": continue
            
            if pdf.get_y() > 250: pdf.add_page()
            
            pdf.set_font("helvetica", "B", 12)
            pdf.set_text_color(79, 70, 229)
            pdf.cell(0, 10, group_name, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
            pdf.set_text_color(0)
            
            if any(x in group_name.lower() for x in ["features", "applications", "benefits"]):
                pdf.set_font("helvetica", "", 9)
                for f in fields:
                    pdf.cell(5)
                    pdf.cell(0, 6, f"- {f['key']}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            else:
                # Table Header
                pdf.set_font("helvetica", "B", 8)
                pdf.cell(50, 7, "Parameter", 1)
                pdf.cell(25, 7, "Symbol", 1)
                pdf.cell(50, 7, "Conditions", 1)
                pdf.cell(15, 7, "Min", 1, 0, "C")
                pdf.cell(15, 7, "Typ", 1, 0, "C")
                pdf.cell(15, 7, "Max", 1, 0, "C")
                pdf.cell(20, 7, "Unit", 1, 0, "C")
                pdf.ln()
                
                pdf.set_font("helvetica", "", 8)
                for f in fields:
                    if pdf.get_y() > 270:
                        pdf.add_page()
                        # Re-header
                        pdf.set_font("helvetica", "B", 8)
                        pdf.cell(50, 7, "Parameter", 1)
                        pdf.cell(25, 7, "Symbol", 1)
                        pdf.cell(50, 7, "Conditions", 1)
                        pdf.cell(15, 7, "Min", 1, 0, "C")
                        pdf.cell(15, 7, "Typ", 1, 0, "C")
                        pdf.cell(15, 7, "Max", 1, 0, "C")
                        pdf.cell(20, 7, "Unit", 1, 0, "C")
                        pdf.ln()
                        pdf.set_font("helvetica", "", 8)

                    curr_x, curr_y = pdf.get_x(), pdf.get_y()
                    pdf.rect(curr_x, curr_y, 50, 7)
                    pdf.set_xy(curr_x + 1, curr_y + 1)
                    pdf.write_subscript(f['key'])
                    
                    pdf.set_xy(curr_x + 50, curr_y)
                    pdf.rect(curr_x + 50, curr_y, 25, 7)
                    pdf.set_xy(curr_x + 51, curr_y + 1)
                    pdf.write_subscript(f.get('symbol',''))
                    
                    pdf.set_xy(curr_x + 75, curr_y)
                    pdf.rect(curr_x + 75, curr_y, 50, 7)
                    pdf.set_xy(curr_x + 76, curr_y + 1)
                    pdf.write_subscript(f.get('conditions',''))
                    
                    pdf.set_xy(curr_x + 125, curr_y)
                    pdf.cell(15, 7, str(f.get('min','-')), 1, 0, "C")
                    pdf.cell(15, 7, str(f.get('typ', f.get('value','-'))), 1, 0, "C")
                    pdf.cell(15, 7, str(f.get('max','-')), 1, 0, "C")
                    pdf.cell(20, 7, str(f.get('unit','-')), 1, 1, "C")
            pdf.ln(5)

        # Curves
        curves = [i for i in prod.images if i.image_type == "curve"]
        if curves:
            pdf.add_page()
            pdf.set_font("helvetica", "B", 14)
            pdf.cell(0, 10, "Characteristic Curves", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
            for i in curves:
                if pdf.get_y() > 220: pdf.add_page()
                try:
                    pdf.image(i.file_path, x=30, w=140)
                    pdf.ln(5)
                except: pass

        # Outlines
        outlines = [i for i in prod.images if i.image_type == "outline"]
        if outlines:
            pdf.add_page()
            pdf.set_font("helvetica", "B", 14)
            pdf.cell(0, 10, "Package Outline", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
            for i in outlines:
                try: pdf.image(i.file_path, x=20, w=160); pdf.ln(5)
                except: pass

        # Revision History
        if prod.changelogs:
            if pdf.get_y() > 220: pdf.add_page()
            else: pdf.ln(10)
            pdf.set_font("helvetica", "B", 14)
            pdf.cell(0, 10, "Revision History", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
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

        output_path = "/Users/terrybot/spec-plm-tool/uploads/spec_B2M006120Y_v7_final.pdf"
        pdf.output(output_path)
        print(f"PDF generated: {output_path}")

if __name__ == "__main__":
    generate_pdf("a5e16db2-1ffd-4fe4-a723-e232cd120d14")
