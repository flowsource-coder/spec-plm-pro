from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

def create_pro_word_template_v7():
    doc = Document()
    
    # 1. Title
    t = doc.add_heading('{{ model_name }}', 0)
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    st = doc.add_paragraph('SiC MOSFET Technical Datasheet')
    st.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # 2. Product Summary (Worked well in v5)
    doc.add_heading('Product Summary', level=1)
    summary_table = doc.add_table(rows=2, cols=4)
    summary_table.style = 'Table Grid'
    summary_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i in range(4):
        summary_table.rows[0].cells[i].text = "{{ data['Product Summary'][" + str(i) + "].key }}"
        summary_table.rows[1].cells[i].text = "{{ data['Product Summary'][" + str(i) + "].value }} {{ data['Product Summary'][" + str(i) + "].unit }}"

    doc.add_paragraph()
    
    # 3. Maximum Ratings Table - FIXED LOOP
    doc.add_heading('Maximum Ratings', level=1)
    # We use a standard for-loop but ensure it's handled as a row loop
    # In docxtpl, if we can't use {% tr %}, we can use a trick:
    # Put the loop tags in a way that doesn't break the table structure.
    
    table = doc.add_table(rows=2, cols=5)
    table.style = 'Table Grid'
    table.autofit = True
    
    hdr = table.rows[0].cells
    hdr[0].text = "Parameter"
    hdr[1].text = "Symbol"
    hdr[2].text = "Conditions"
    hdr[3].text = "Value"
    hdr[4].text = "Unit"
    
    # The trick: Use standard for loop but in a single row. 
    # To avoid the 'narrow column' issue, we MUST ensure the cell width is defined.
    row = table.rows[1].cells
    row[0].text = "{% for item in data['Maximum Ratings'] %}{{ item.key }}"
    row[1].text = "{{ item.symbol }}"
    row[2].text = "{{ item.conditions }}"
    row[3].text = "{{ item.value }}"
    row[4].text = "{{ item.unit }}{% endfor %}"

    # Manually set widths to ensure they don't collapse
    widths = [Inches(2.5), Inches(1.0), Inches(2.0), Inches(1.0), Inches(1.0)]
    for r in table.rows:
        for i, width in enumerate(widths):
            r.cells[i].width = width

    doc.add_paragraph()
    
    # 4. Static Characteristics
    doc.add_heading('Static Characteristics', level=1)
    table_s = doc.add_table(rows=2, cols=7)
    table_s.style = 'Table Grid'
    hdr = table_s.rows[0].cells
    hdr[0].text = "Parameter"; hdr[1].text = "Symbol"; hdr[2].text = "Conditions"
    hdr[3].text = "Min"; hdr[4].text = "Typ"; hdr[5].text = "Max"; hdr[6].text = "Unit"
    
    row_s = table_s.rows[1].cells
    row_s[0].text = "{% for item in data['Static Characteristics'] %}{{ item.key }}"
    row_s[1].text = "{{ item.symbol }}"
    row_s[2].text = "{{ item.conditions }}"
    row_s[3].text = "{{ item.min }}"
    row_s[4].text = "{{ item.typ }}"
    row_s[5].text = "{{ item.max }}"
    row_s[6].text = "{{ item.unit }}{% endfor %}"
    
    s_widths = [Inches(1.8), Inches(0.8), Inches(1.8), Inches(0.6), Inches(0.6), Inches(0.6), Inches(0.8)]
    for r in table_s.rows:
        for i, width in enumerate(s_widths):
            r.cells[i].width = width

    # 5. Curves & Outlines
    doc.add_page_break()
    doc.add_heading('Characteristic Curves', level=1)
    doc.add_paragraph('{% for curve in curves %}{{ curve }}{% endfor %}')
    
    doc.add_page_break()
    doc.add_heading('Package Outline', level=1)
    doc.add_paragraph('{% for outline in outlines %}{{ outline }}{% endfor %}')

    doc_path = "/Users/terrybot/spec-plm-tool/backend/templates/sic_mosfet_template_v7.docx"
    doc.save(doc_path)
    print(f"Template v7 created: {doc_path}")

if __name__ == "__main__":
    create_pro_word_template_v7()
