from docx import Document

def create_default_template():
    doc = Document()
    doc.add_heading('Product Specification Sheet', 0)
    
    doc.add_paragraph('Model Name: {{ model_name }}')
    doc.add_paragraph('Date: {{ generated_date }}')
    
    table = doc.add_table(rows=1, cols=2)
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Parameter'
    hdr_cells[1].text = 'Value'
    
    # Add some placeholder rows
    row = table.add_row().cells
    row[0].text = 'Vces (Collector-Emitter Voltage)'
    row[1].text = '{{ vces }} V'
    
    row = table.add_row().cells
    row[0].text = 'Ic (Collector Current)'
    row[1].text = '{{ ic }} A'
    
    row = table.add_row().cells
    row[0].text = 'Package Type'
    row[1].text = '{{ package }}'

    doc.save('spec-plm-tool/templates/default_spec.docx')

if __name__ == "__main__":
    create_default_template()
