
# Add this function at the top of main.py
def extract_yolo_images(pdf_path):
    import subprocess
    result = subprocess.run(
        ["python3", "/tmp/yolo_extract.py", pdf_path, "150", "0.3"],
        capture_output=True, text=True, timeout=180
    )
    if result.returncode == 0:
        import json
        return json.loads(result.stdout)
    return []

import os
import json
import base64
import fitz
import tempfile
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Form, Depends, Request
from fastapi.responses import Response, JSONResponse
from pydantic import BaseModel

app = FastAPI()

# Categories endpoint
@app.get("/categories")
def get_categories():
    from .database import Session, Category
    session = Session()
    categories = session.query(Category).all()
    session.close()
    return [{"id": c.id, "name": c.name, "schema_def": json.loads(c.schema_def) if c.schema_def else {}} for c in categories]

# Convert PDF endpoint
@app.post("/convert-pdf")
async def convert_pdf(file: UploadFile = File(...)):
    content = await file.read()
    filename = file.filename
    blocks = []
    tmp_path = "/tmp/temp.pdf"
    
    with open(tmp_path, "wb") as f:
        f.write(content)
    
    # 1. Generate DOCX first
    docx_b64 = ""
    try:
        from .pdf_converter import convert_pdf_bytes_to_word
        docx_bytes = convert_pdf_bytes_to_word(content, filename)
        docx_b64 = base64.b64encode(docx_bytes).decode('utf-8')
    except Exception as e:
        print(f"DOCX error: {e}")
    
    # 2. Extract text/tables using Azure
    try:
        from .pdf_converter import extract_with_azure
        azure_blocks = extract_with_azure(tmp_path)
        blocks.extend(azure_blocks)
    except Exception as e:
        print(f"Azure error: {e}")
    
    # Extract text using PyMuPDF as backup
    try:
        doc = fitz.open(tmp_path)
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            if text and text.strip():
                blocks.append({"id": f"text_{page_num}", "type": "text", "content": text.strip()[:500]})
        doc.close()
    except Exception as e:
        print(f"PyMuPDF error: {e}")
    
    os.unlink(tmp_path)
    return {"success": True, "blocks": blocks, "docx_b64": docx_b64}

# Extract figures using YOLO
@app.post("/extract-figures-yolo")
def extract_figures_yolo(file: UploadFile = File(...)):
    import subprocess
    import tempfile
    import json
    
    content = file.file.read()
    
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
        tmp.write(content)
        tmp_path = tmp.name
    
    try:
        # Run standalone script and capture output
        proc = subprocess.Popen(
            ["python3", "/tmp/yolo_extract.py", tmp_path, "150", "0.3"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        stdout, stderr = proc.communicate(timeout=180)
        
        stdout_str = stdout.decode('utf-8', errors='ignore')
        
        if proc.returncode == 0 and stdout_str.strip():
            # Parse JSON output (skip the loading messages)
            lines = stdout_str.strip().split('\n')
            json_line = lines[-1]  # Last line should be JSON
            images_b64 = json.loads(json_line)
            images = [{"page": i+1, "image_b64": b64} for i, b64 in enumerate(images_b64)]
            return {"success": True, "count": len(images), "images": images}
    
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
    
    return {"success": False, "error": "YOLO extraction failed"}

# Generate from canvas
@app.post("/generate-from-canvas")
async def generate_from_canvas(request: Request):
    try:
        body = await request.json()
        title = body.get('title', 'spec')
        blocks = body.get('blocks', [])
        
        from .pdf_converter import generate_docx_from_blocks
        docx_bytes = generate_docx_from_blocks(title, blocks)
        
        return Response(
            content=docx_bytes,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": f"attachment; filename={title}.docx"}
        )
    except Exception as e:
        return {"error": str(e)}

# Save product
@app.post("/products/save-canvas")
async def save_canvas(request: Request):
    try:
        body = await request.json()
        title = body.get('title', 'Untitled')
        blocks = body.get('blocks', [])
        
        # Simple in-memory storage for now
        return {"success": True, "product_id": "1"}
    except Exception as e:
        return {"error": str(e)}

# Database models
class Product:
    id = 1
    name = "test"

class Category:
    id = 1
    name = "test"
    schema_def = "{}"

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
