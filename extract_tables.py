import pdfplumber
import json
import os

pdf_path = "/Users/terrybot/.openclaw/media/inbound/file_18---4836bf56-75b8-434a-b799-9c39b1e893cf.pdf"
output_file = "/Users/terrybot/spec-plm-tool/extracted_basic/tables.json"

all_tables = {}

with pdfplumber.open(pdf_path) as pdf:
    for i, page in enumerate(pdf.pages):
        tables = page.extract_tables()
        if tables:
            all_tables[f"Page_{i+1}"] = tables

with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(all_tables, f, indent=2, ensure_ascii=False)

print(f"Extracted tables to {output_file}")
