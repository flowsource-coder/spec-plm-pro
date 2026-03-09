from docx import Document

doc = Document()
doc.add_heading('Product Specification Sheet', 0)

doc.add_paragraph('Model Name: {{ model_name }}')
doc.add_paragraph('Status: {{ status }}')
doc.add_paragraph('Generated Date: {{ generated_date }}')

doc.add_heading('Technical Specifications', level=1)
doc.add_paragraph('Chipset: {{ chipset }}')
doc.add_paragraph('Battery: {{ battery }}')
doc.add_paragraph('Dimensions: {{ dimensions }}')

doc.save("/Users/terrybot/spec-plm-tool/backend/templates/default_spec.docx")
print("Template created successfully.")
