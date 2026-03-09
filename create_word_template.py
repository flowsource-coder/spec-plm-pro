from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def create_clean_template():
    doc = Document()
    
    # Title
    t = doc.add_heading('{{ model_name }}', 0)
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Horizontal Summary
    doc.add_heading('Product Summary', level=1)
    table = doc.add_table(rows=2, cols=4)
    table.style = 'Table Grid'
    for i in range(4):
        table.rows[0].cells[i].text = "{{ data['Product Summary'][" + str(i) + "].key }}"
        table.rows[1].cells[i].text = "{{ data['Product Summary'][" + str(i) + "].value }} {{ data['Product Summary'][" + str(i) + "].unit }}"

    doc.add_paragraph()
    # Visuals placeholder
    doc.add_paragraph("{{ product_images[0] }} {{ diagrams[0] }}")

    # Features
    doc.add_heading('Features', level=1)
    doc.add_paragraph('{% for item in data["Features"] %}• {{ item.key }}\n{% endfor %}')

    # Maximum Ratings
    doc.add_heading('Maximum Ratings', level=1)
    # Using a simple list style for tables to avoid complex docxtpl tr loops in code
    doc.add_paragraph('{% for item in data["Maximum Ratings"] %}{{ item.key }} ({{ item.symbol }}): {{ item.value }} {{ item.unit }}\n{% endfor %}')

    # Static Characteristics
    doc.add_heading('Static Characteristics', level=1)
    doc.add_paragraph('{% for item in data["Static Characteristics"] %}{{ item.key }} ({{ item.symbol }}): {{ item.min }}/{{ item.typ }}/{{ item.max }} {{ item.unit }}\n{% endfor %}')

    doc.add_page_break()
    doc.add_heading('Characteristic Curves', level=1)
    doc.add_paragraph('{% for curve in curves %}{{ curve }}{% endfor %}')

    doc.add_page_break()
    doc.add_heading('Package Outline', level=1)
    doc.add_paragraph('{% for outline in outlines %}{{ outline }}{% endfor %}')

    doc.save("/Users/terrybot/spec-plm-tool/backend/templates/sic_mosfet_template.docx")
    print("Clean template created.")

if __name__ == "__main__":
    create_clean_template()
