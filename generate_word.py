from sqlmodel import Session, create_engine, select
import sys
import os
from datetime import datetime
from uuid import UUID
from docxtpl import DocxTemplate, InlineImage, RichText
from docx.shared import Mm

# Add current directory to path
sys.path.append(os.getcwd())

from backend.models import Product, ProductImage, CompanyInfo, ChangeLog

engine = create_engine('sqlite:////Users/terrybot/spec-plm-tool/spec_tool.db')

def format_subscript_docx(text: str):
    if not text or '_' not in text: return text
    rt = RichText()
    parts = text.split('_')
    rt.add(parts[0])
    for part in parts[1:]:
        # Handle cases like V_GS(th)
        if '(' in part and ')' in part:
            sub_part = part.split('(')[0]
            rest = '(' + part.split('(')[1]
            rt.add(sub_part, subscript=True)
            rt.add(rest)
        else:
            rt.add(part, subscript=True)
    return rt

def generate_word(product_id_str: str):
    product_id = UUID(product_id_str)
    with Session(engine) as session:
        prod = session.get(Product, product_id)
        company = session.exec(select(CompanyInfo)).first()
        if not prod: return

        template_path = "/Users/terrybot/spec-plm-tool/backend/templates/sic_mosfet_template_v7.docx"
        # Ensure template exists
        import subprocess
        subprocess.run(["python3", "/Users/terrybot/spec-plm-tool/create_word_template_v2.py"])
        
        doc = DocxTemplate(template_path)
        
        # Prepare formatted data with subscripts
        formatted_data = {}
        for group_name, fields in prod.data.items():
            rows = []
            for f in fields:
                row = {
                    "key": format_subscript_docx(f.get('key', '')),
                    "symbol": format_subscript_docx(f.get('symbol', '')),
                    "conditions": format_subscript_docx(f.get('conditions', '')),
                    "value": f.get('value', ''),
                    "min": f.get('min', '-'),
                    "typ": f.get('typ', '-'),
                    "max": f.get('max', '-'),
                    "unit": f.get('unit', '')
                }
                rows.append(row)
            formatted_data[group_name] = rows

        # Prepare images
        product_images = []
        diagrams = []
        outlines = []
        curves = []
        
        for img in prod.images:
            if not os.path.exists(img.file_path): continue
            if img.image_type == "product":
                product_images.append(InlineImage(doc, img.file_path, width=Mm(65)))
            elif img.image_type == "diagram":
                diagrams.append(InlineImage(doc, img.file_path, width=Mm(55)))
            elif img.image_type == "outline":
                outlines.append(InlineImage(doc, img.file_path, width=Mm(120)))
            elif img.image_type == "curve":
                curves.append(InlineImage(doc, img.file_path, width=Mm(100)))

        context = {
            "model_name": prod.model_name,
            "company": company.company_name,
            "data": formatted_data,
            "product_images": product_images if product_images else [""],
            "diagrams": diagrams if diagrams else [""],
            "outlines": outlines,
            "curves": curves,
            "history": prod.changelogs,
            "generated_date": datetime.now().strftime("%Y-%m-%d")
        }
        
        if company.logo_path and os.path.exists(company.logo_path):
            context["logo"] = InlineImage(doc, company.logo_path, width=Mm(30))

        doc.render(context)
        output_path = f"/Users/terrybot/spec-plm-tool/uploads/spec_{prod.model_name}_v2.docx"
        doc.save(output_path)
        print(f"Word generated: {output_path}")

if __name__ == "__main__":
    # First ensure template exists
    import subprocess
    subprocess.run(["python3", "/Users/terrybot/spec-plm-tool/create_word_template.py"])
    generate_word("a5e16db2-1ffd-4fe4-a723-e232cd120d14")
