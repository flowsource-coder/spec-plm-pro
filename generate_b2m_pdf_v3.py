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

    def render_subscript_text(self, text, x, y, size=8, is_bold=False):
        """
        Improved subscript rendering using absolute positioning.
        """
        if not text: return
        
        font_style = "B" if is_bold else ""
        self.set_font("helvetica", font_style, size)
        
        parts = text.split('_')
        curr_x = x
        
        # Main text
        main_text = parts[0]
        self.text(curr_x, y + (size * 0.8), main_text) # text() Y is bottom-left
        curr_x += self.get_string_width(main_text)
        
        # Subscripts
        for part in parts[1:]:
            # Use a smaller font for subscript
            sub_size = size * 0.6
            self.set_font("helvetica", font_style, sub_size)
            # Position lower: about 1/4 of the original size down
            y_offset = size * 0.2
            self.text(curr_x, y + (size * 0.8) + y_offset, part)
            curr_x += self.get_string_width(part) + 0.5
            # Reset font
            self.set_font("helvetica", font_style, size)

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
        
        # Product Summary - Horizontal Layout
        if "Product Summary" in prod.data:
            fields = prod.data["Product Summary"]
            pdf.set_font("helvetica", "B", 12)
            pdf.set_text_color(79, 70, 229)
            pdf.cell(0, 10, "Product Summary", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
            pdf.set_text_color(0)
            
            col_width = 190 / len(fields)
            
            # Row 1: Headers
            start_x, start_y = pdf.get_x(), pdf.get_y()
            for i, f in enumerate(fields):
                cell_x = start_x + (i * col_width)
                pdf.rect(cell_x, start_y, col_width, 8)
                # Center subscript text logic
                text_w = pdf.get_string_width(f['key'])
                offset = (col_width - text_w) / 2
                pdf.render_subscript_text(f['key'], cell_x + offset, start_y + 1, size=9, is_bold=True)

            # Row 2: Values
            pdf.set_xy(start_x, start_y + 8)
            pdf.set_font("helvetica", "", 10)
            for f in fields:
                val_str = f"{f.get('value', f.get('typ',''))} {f.get('unit','')}"
                pdf.cell(col_width, 10, val_str, 1, 0, "C")
            pdf.ln(15)

            # Visuals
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
            if pdf.get_y() > 240: pdf.add_page()
            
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
                pdf.cell(50, 7, "Parameter", 1, 0, "C")
                pdf.cell(25, 7, "Symbol", 1, 0, "C")
                pdf.cell(50, 7, "Conditions", 1, 0, "C")
                pdf.cell(15, 7, "Min", 1, 0, "C")
                pdf.cell(15, 7, "Typ", 1, 0, "C")
                pdf.cell(15, 7, "Max", 1, 0, "C")
                pdf.cell(20, 7, "Unit", 1, 1, "C")
                
                pdf.set_font("helvetica", "", 8)
                for f in fields:
                    if pdf.get_y() > 270:
                        pdf.add_page()
                        # Repeat header
                        pdf.set_font("helvetica", "B", 8)
                        pdf.cell(50, 7, "Parameter", 1, 0, "C")
                        pdf.cell(25, 7, "Symbol", 1, 0, "C")
                        pdf.cell(50, 7, "Conditions", 1, 0, "C")
                        pdf.cell(15, 7, "Min", 1, 0, "C")
                        pdf.cell(15, 7, "Typ", 1, 0, "C")
                        pdf.cell(15, 7, "Max", 1, 0, "C")
                        pdf.cell(20, 7, "Unit", 1, 1, "C")
                        pdf.set_font("helvetica", "", 8)

                    row_h = 8
                    curr_x, curr_y = pdf.get_x(), pdf.get_y()
                    
                    pdf.rect(curr_x, curr_y, 50, row_h)
                    pdf.render_subscript_text(f['key'], curr_x + 2, curr_y + 1.5, size=8)
                    
                    pdf.rect(curr_x + 50, curr_y, 25, row_h)
                    pdf.render_subscript_text(f.get('symbol',''), curr_x + 51, curr_y + 1.5, size=8)
                    
                    pdf.rect(curr_x + 75, curr_y, 50, row_h)
                    pdf.render_subscript_text(f.get('conditions',''), curr_x + 76, curr_y + 1.5, size=8)
                    
                    pdf.set_xy(curr_x + 125, curr_y)
                    pdf.cell(15, row_h, str(f.get('min','-')), 1, 0, "C")
                    pdf.cell(15, row_h, str(f.get('typ', f.get('value','-'))), 1, 0, "C")
                    pdf.cell(15, row_h, str(f.get('max','-')), 1, 0, "C")
                    pdf.cell(20, row_h, str(f.get('unit','-')), 1, 1, "C")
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
                    pdf.image(i.file_path, x=35, w=130)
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

        output_path = "/Users/terrybot/spec-plm-tool/uploads/spec_B2M006120Y_v9_precision.pdf"
        pdf.output(output_path)
        print(f"PDF generated: {output_path}")

if __name__ == "__main__":
    generate_pdf("a5e16db2-1ffd-4fe4-a723-e232cd120d14")
