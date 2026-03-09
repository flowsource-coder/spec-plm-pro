from fastapi import FastAPI, Depends, HTTPException, File, UploadFile
from sqlmodel import Session, create_engine, select, SQLModel
from datetime import datetime
import shutil, os, re, json
from uuid import UUID
from fpdf import FPDF
from io import BytesIO

app = FastAPI(title="Spec PLM Tool")
os.makedirs("uploads", exist_ok=True)
from fastapi.staticfiles import StaticFiles
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

engine = create_engine("sqlite:///spec_tool.db", connect_args={"check_same_thread": False})

def create_db():
    SQLModel.metadata.create_all(engine)

def get_db():
    with Session(engine) as s: yield s

@app.on_event("startup")
def init():
    create_db()

# ============ PARSING ============

def extract_pdf(file_bytes):
    import pdfplumber
    result = {"text": "", "tables": []}
    with pdfplumber.open(BytesIO(file_bytes)) as pdf:
        for p_idx, p in enumerate(pdf.pages):
            txt = p.extract_text() or ""
            # Clean
            txt = re.sub(r'([A-Z])\s+([A-Z])', r'\1\2', txt)
            txt = re.sub(r'(\d)\s+(\d)', r'\1\2', txt)
            result["text"] += f"[PAGE {p_idx+1}]{txt}\n"
            
            for t in p.extract_tables():
                if t: result["tables"].append({"page": p_idx+1, "data": t})
    return result

def parse_spec(data):
    text = data.get("text", "")
    tables = data.get("tables", [])
    
    result = {"model_name": "", "groups": []}
    
    # Find model from first line
    first_line = text.split('\n')[0].strip()
    m = re.match(r'^([A-Z]+\d+[A-Z0-9]*)', first_line)
    if m:
        result["model_name"] = m.group(1)
    
    # Page-based section detection
    page_sections = {
        1: "Product Summary",
        2: "Maximum Ratings", 
        3: "Electrical Characteristics",
        4: "Mechanical Characteristics",
    }
    
    # Parse each table
    for tbl_info in tables:
        tbl = tbl_info["data"]
        page = tbl_info.get("page", 1)
        
        if not tbl or len(tbl) < 2:
            continue
        
        # Get header
        hdr = [str(c).replace('\n',' ').strip() if c else "" for c in tbl[0]]
        
        # Determine section name
        hdr_text = " ".join(hdr).lower()
        
        if "rating" in hdr_text or "max" in hdr_text:
            sec = "Maximum Ratings"
        elif "characteristic" in hdr_text:
            sec = "Electrical Characteristics"
        elif "diode" in hdr_text:
            sec = "Body Diode"
        elif "thermal" in hdr_text:
            sec = "Thermal Characteristics"
        elif "isolation" in hdr_text or "module" in hdr_text:
            sec = "Mechanical Characteristics"
        else:
            sec = page_sections.get(page, "Parameters")
        
        # Skip if already have this section
        if any(g["name"] == sec for g in result["groups"]):
            continue
        
        fields = []
        seen = set()
        
        for row in tbl[1:]:
            if not row or len(row) < 2:
                continue
            
            # Get parameter name from first column
            key = str(row[0]).replace('\n',' ').strip() if row[0] else ""
            if not key or len(key) < 2:
                continue
            
            # Skip header-like
            key_lc = key.lower()
            if any(x in key_lc for x in ['symbol', 'note', 'min', 'max', 'typ', 'unit', 'condition', 'parameter']):
                continue
            
            if key_lc in seen:
                continue
            seen.add(key_lc)
            
            # Build field
            f = {"key": key, "symbol": "", "conditions": "", "min": "", "typ": "", "max": "", "unit": "", "value": "", "isRange": False}
            
            # Get symbol from column 2
            if len(row) > 1 and row[1]:
                sym = str(row[1]).replace('\n',' ').strip()
                if sym and len(sym) < 15:
                    f["symbol"] = sym
            
            # Extract all numeric values from remaining columns
            nums = []
            for c in row[2:]:
                if c:
                    s = str(c).replace('\n',' ').strip()
                    if s and s != '-' and re.search(r'\d', s):
                        # Extract number
                        num_match = re.search(r'[\d\.]+', s)
                        if num_match:
                            nums.append(num_match.group())
            
            # Also extract unit from last column
            if len(row) > 2 and row[-1]:
                unit = str(row[-1]).replace('\n',' ').strip()
                if unit and re.match(r'^[µumnkM]?[VvAaWwΩ℃°%]+$', unit, re.I):
                    f["unit"] = unit
            
            # Assign numbers
            if len(nums) >= 3:
                f["min"], f["typ"], f["max"] = nums[0], nums[1], nums[2]
                f["isRange"] = True
            elif len(nums) == 2:
                f["typ"], f["max"] = nums[0], nums[1]
                f["isRange"] = True
            elif len(nums) == 1:
                f["typ"] = nums[0]
            
            fields.append(f)
        
        if fields:
            result["groups"].append({"name": sec, "fields": fields})
    
    return result

# ============ ROUTES ============

@app.post("/parse-file")
async def parse_file(file: UploadFile = File(...)):
    content = await file.read()
    import pdfplumber
    if file.filename.endswith('.pdf'):
        data = extract_pdf(content)
    else:
        return {"error": "Only PDF supported"}
    
    parsed = parse_spec(data)
    if not parsed["model_name"]:
        parsed["model_name"] = os.path.splitext(file.filename)[0]
    
    return {"filename": file.filename, "parsed_data": parsed}

# (Other routes unchanged)
