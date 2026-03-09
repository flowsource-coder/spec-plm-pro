from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

def create_professional_template():
    doc = Document()
    
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.5)
        section.bottom_margin = Inches(0.5)
        section.left_margin = Inches(0.5)
        section.right_margin = Inches(0.5)

    # --- Header ---
    header = section.header
    htable = header.add_table(1, 2, Inches(7.5))
    htable.cell(0, 0).text = "{{ company }}"
    p = htable.cell(0, 1).paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.add_run("{{ logo }}")

    # --- Title ---
    doc.add_heading('{{ model_name }}', 0).alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph('Half Bridge IGBT Module Preliminary datasheet').alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph("Generated Date: {{ generated_date }}").alignment = WD_ALIGN_PARAGRAPH.RIGHT

    # --- THE LOOP ---
    # We use standard Jinja 'for' loops. To repeat table rows, docxtpl handles 
    # {% for %} inside a row automatically if it wraps the whole row content.
    
    doc.add_paragraph("{% for group_name, fields in data.items() %}")
    doc.add_heading("{{ group_name }}", level=1)
    
    # 1. Product Summary Logic
    doc.add_paragraph("{% if 'Summary' in group_name %}")
    table_s = doc.add_table(rows=2, cols=5)
    table_s.style = 'Table Grid'
    hdr_s = table_s.rows[0].cells
    hdr_s[0].text = 'Product Type'; hdr_s[1].text = 'Vces'; hdr_s[2].text = 'Ic'; hdr_s[3].text = 'Vce(sat)'; hdr_s[4].text = 'Package'
    
    row_s = table_s.rows[1].cells
    # Standard docxtpl row loop: tags must be in the FIRST and LAST cell of the row
    row_s[0].text = "{% for f in fields %}{{ f.key }}"
    row_s[1].text = "{{ f.symbol }}"
    row_s[2].text = "{{ f.conditions }}"
    row_s[3].text = "{{ f.value if not f.isRange else f.typ }}"
    row_s[4].text = "{{ f.unit }}{% endfor %}"
    
    # Visuals
    doc.add_paragraph("")
    doc.add_paragraph("{% for pimg in product_images %}{{ pimg }}{% endfor %}")
    doc.add_paragraph("{% for dimg in diagrams %}{{ dimg }}{% endfor %}")
    doc.add_paragraph("{% endif %}")

    # 2. List Mode
    doc.add_paragraph("{% if 'Features' in group_name or 'Applications' in group_name %}")
    doc.add_paragraph("{% for f in fields %}")
    p = doc.add_paragraph(style='List Bullet')
    p.add_run("{{ f.key }}")
    doc.add_paragraph("{% endfor %}")
    doc.add_paragraph("{% endif %}")

    # 3. Ratings Table
    doc.add_paragraph("{% if 'Ratings' in group_name or 'Maximum' in group_name %}")
    table_r = doc.add_table(rows=2, cols=5)
    table_r.style = 'Table Grid'
    hdr_r = table_r.rows[0].cells
    hdr_r[0].text = 'Parameter'; hdr_r[1].text = 'Symbol'; hdr_r[2].text = 'Conditions'; hdr_r[3].text = 'Value'; hdr_r[4].text = 'Unit'
    
    row_r = table_r.rows[1].cells
    row_r[0].text = "{% for f in fields %}{{ f.key }}"
    row_r[1].text = "{{ f.symbol }}"
    row_r[2].text = "{{ f.conditions }}"
    row_r[3].text = "{{ f.value if not f.isRange else f.typ }}"
    row_r[4].text = "{{ f.unit }}{% endfor %}"
    doc.add_paragraph("{% endif %}")

    # 4. Tech Table
    doc.add_paragraph("{% if 'Characteristics' in group_name %}")
    table_t = doc.add_table(rows=2, cols=7)
    table_t.style = 'Table Grid'
    hdr_t = table_t.rows[0].cells
    hdr_t[0].text = 'Parameter'; hdr_t[1].text = 'Symbol'; hdr_t[2].text = 'Conditions'; hdr_t[3].text = 'Min'; hdr_t[4].text = 'Typ'; hdr_t[5].text = 'Max'; hdr_t[6].text = 'Unit'
    
    row_t = table_t.rows[1].cells
    row_t[0].text = "{% for f in fields %}{{ f.key }}"
    row_t[1].text = "{{ f.symbol }}"
    row_t[2].text = "{{ f.conditions }}"
    row_t[3].text = "{{ f.min if f.isRange else '-' }}"
    row_t[4].text = "{{ f.typ if f.isRange else f.value }}"
    row_t[5].text = "{{ f.max if f.isRange else '-' }}"
    row_t[6].text = "{{ f.unit }}{% endfor %}"
    doc.add_paragraph("{% endif %}")

    doc.add_paragraph("{% endfor %}")

    # --- Curves ---
    doc.add_page_break()
    doc.add_heading('Characteristic Curves', level=1)
    doc.add_paragraph("{% for curve in curves %}{{ curve.image }}{% endfor %}")

    # --- Outlines ---
    doc.add_page_break()
    doc.add_heading('Package Outlines', level=1)
    doc.add_paragraph("{% for out in outlines %}{{ out }}{% endfor %}")

    # --- History ---
    doc.add_page_break()
    doc.add_heading('Revision History', level=1)
    htable = doc.add_table(rows=2, cols=3)
    htable.style = 'Table Grid'
    hdr_h = htable.rows[0].cells
    hdr_h[0].text = 'Date'; hdr_h[1].text = 'Revision'; hdr_h[2].text = 'Changes'
    row_h = htable.rows[1].cells
    row_h[0].text = "{% for log in history %}{{ log.date }}"
    row_h[1].text = "{{ log.version }}"
    row_h[2].text = "{{ log.changes }}{% endfor %}"

    # --- Footer ---
    footer = section.footer
    f = footer.add_table(1, 1, Inches(7.5))
    f.cell(0,0).paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    f.cell(0,0).paragraphs[0].add_run("{{ company }} | {{ web }} | {{ email }}").font.size = Pt(8)

    template_dir = "/Users/terrybot/spec-plm-tool/templates"
    os.makedirs(template_dir, exist_ok=True)
    path = os.path.join(template_dir, "default_spec.docx")
    doc.save(path)
    print(f"Fixed template updated at: {path}")

if __name__ == "__main__":
    create_professional_template()
