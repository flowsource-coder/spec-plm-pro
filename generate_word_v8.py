from sqlmodel import Session, create_engine, select
import sys
import os
from datetime import datetime
from uuid import UUID
from docx import Document
from docx.shared import Pt, Mm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

# Add current directory to path
sys.path.append(os.getcwd())

from backend.models import Product, ProductImage, CompanyInfo

engine = create_engine('sqlite:////Users/terrybot/spec-plm-tool/spec_tool.db')

def add_subscript_run(paragraph, text):
    """Helper to add text with subscripts (noted by _) to a paragraph"""
    if not text:
        return
    parts = text.split('_')
    paragraph.add_run(parts[0])
    for part in parts[1:]:
        # Handle simple parenthesis after subscript like V_GS(th)
        if '(' in part and ')' in part:
            sub_part = part.split('(')[0]
            rest = '(' + part.split('(')[1]
            run = paragraph.add_run(sub_part)
            run.font.subscript = True
            paragraph.add_run(rest)
        else:
            run = paragraph.add_run(part)
            run.font.subscript = True

def generate_spec_v8(product_id_str: str):
    product_id = UUID(product_id_str)
    with Session(engine) as session:
        prod = session.get(Product, product_id)
        company = session.exec(select(CompanyInfo)).first()
        if not prod:
            print("Product not found")
            return

        doc = Document()
        
        # 1. Header (Company Info)
        section = doc.sections[0]
        header = section.header
        hp = header.paragraphs[0]
        hp.text = f"{company.company_name} | {company.website}"
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT

        # 2. Title
        t = doc.add_heading(prod.model_name, 0)
        t.alignment = WD_ALIGN_PARAGRAPH.CENTER
        st = doc.add_paragraph('SiC MOSFET Technical Datasheet')
        st.alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.add_paragraph()

        # 3. Product Summary
        if "Product Summary" in prod.data:
            doc.add_heading('Product Summary', level=1)
            summary_fields = prod.data["Product Summary"]
            table = doc.add_table(rows=2, cols=len(summary_fields))
            table.style = 'Table Grid'
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            
            for i, field in enumerate(summary_fields):
                # Header row
                p = table.rows[0].cells[i].paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                add_subscript_run(p, field['key'])
                
                # Value row
                val_p = table.rows[1].cells[i].paragraphs[0]
                val_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                val_str = f"{field.get('value', field.get('typ',''))} {field.get('unit','')}"
                val_p.add_run(val_str).bold = True
            doc.add_paragraph()

        # 4. Images (Product + Diagram)
        img_table = doc.add_table(rows=1, cols=2)
        p_img = [i for i in prod.images if i.image_type == "product"]
        d_img = [i for i in prod.images if i.image_type == "diagram"]
        
        if p_img and os.path.exists(p_img[0].file_path):
            run = img_table.rows[0].cells[0].paragraphs[0].add_run()
            run.add_picture(p_img[0].file_path, width=Inches(2.5))
        if d_img and os.path.exists(d_img[0].file_path):
            run = img_table.rows[0].cells[1].paragraphs[0].add_run()
            run.add_picture(d_img[0].file_path, width=Inches(2.5))
        doc.add_paragraph()

        # 5. Features & Applications
        if "Features" in prod.data:
            doc.add_heading('Features', level=1)
            for f in prod.data["Features"]:
                doc.add_paragraph(f"• {f['key']}", style='List Bullet')
        
        if "Typical Applications" in prod.data:
            doc.add_heading('Typical Applications', level=1)
            for f in prod.data["Typical Applications"]:
                doc.add_paragraph(f"• {f['key']}", style='List Bullet')

        # 6. Maximum Ratings
        if "Maximum Ratings" in prod.data:
            doc.add_heading('Maximum Ratings', level=1)
            fields = prod.data["Maximum Ratings"]
            table = doc.add_table(rows=1, cols=5)
            table.style = 'Table Grid'
            hdr_cells = table.rows[0].cells
            for idx, text in enumerate(["Parameter", "Symbol", "Conditions", "Value", "Unit"]):
                hdr_cells[idx].text = text
                hdr_cells[idx].paragraphs[0].runs[0].bold = True
            
            for item in fields:
                row_cells = table.add_row().cells
                add_subscript_run(row_cells[0].paragraphs[0], item.get('key',''))
                add_subscript_run(row_cells[1].paragraphs[0], item.get('symbol',''))
                add_subscript_run(row_cells[2].paragraphs[0], item.get('conditions',''))
                row_cells[3].text = str(item.get('value', ''))
                row_cells[4].text = item.get('unit', '')
            
            # Set widths
            widths = [Inches(2.0), Inches(0.8), Inches(2.2), Inches(0.8), Inches(0.7)]
            for row in table.rows:
                for idx, width in enumerate(widths):
                    row.cells[idx].width = width
            doc.add_paragraph()

        # 7. Static Characteristics
        if "Static Characteristics" in prod.data:
            doc.add_heading('Static Characteristics', level=1)
            fields = prod.data["Static Characteristics"]
            table = doc.add_table(rows=1, cols=7)
            table.style = 'Table Grid'
            headers = ["Parameter", "Symbol", "Conditions", "Min", "Typ", "Max", "Unit"]
            for idx, text in enumerate(headers):
                table.rows[0].cells[idx].text = text
                table.rows[0].cells[idx].paragraphs[0].runs[0].bold = True
            
            for item in fields:
                row_cells = table.add_row().cells
                add_subscript_run(row_cells[0].paragraphs[0], item.get('key',''))
                add_subscript_run(row_cells[1].paragraphs[0], item.get('symbol',''))
                add_subscript_run(row_cells[2].paragraphs[0], item.get('conditions',''))
                row_cells[3].text = str(item.get('min', '-'))
                row_cells[4].text = str(item.get('typ', '-'))
                row_cells[5].text = str(item.get('max', '-'))
                row_cells[6].text = item.get('unit', '')

            s_widths = [Inches(1.5), Inches(0.8), Inches(1.8), Inches(0.5), Inches(0.5), Inches(0.5), Inches(0.7)]
            for row in table.rows:
                for idx, width in enumerate(s_widths):
                    row.cells[idx].width = width
            doc.add_paragraph()

        # 8. Characteristic Curves
        curves = [i for i in prod.images if i.image_type == "curve"]
        if curves:
            doc.add_page_break()
            doc.add_heading('Characteristic Curves', level=1)
            for i in curves:
                if os.path.exists(i.file_path):
                    doc.add_paragraph(i.title)
                    doc.add_picture(i.file_path, width=Inches(5))
                    doc.add_paragraph()

        # 9. Package Outline
        outlines = [i for i in prod.images if i.image_type == "outline"]
        if outlines:
            doc.add_page_break()
            doc.add_heading('Package Outline', level=1)
            for i in outlines:
                if os.path.exists(i.file_path):
                    doc.add_picture(i.file_path, width=Inches(6))
        
        # 10. Footer
        footer = section.footer
        fp = footer.paragraphs[0]
        fp.text = f"Confidential - {prod.model_name} Spec Sheet"
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER

        output_path = f"/Users/terrybot/spec-plm-tool/uploads/spec_{prod.model_name}_v8_final.docx"
        doc.save(output_path)
        print(f"Word generated with python-docx: {output_path}")

if __name__ == "__main__":
    generate_spec_v8("a5e16db2-1ffd-4fe4-a723-e232cd120d14")
