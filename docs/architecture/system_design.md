# Spec & PLM Tool - System Architecture Design

## 1. System Overview
**Goal:** A web-based application for collaborative product specification management and automated spec sheet generation.

### Key Capabilities
- **Input:** Upload competitor/existing spec sheets (PDF/Word).
- **Processing:** Extract parameters, manual review/edit, template selection.
- **Output:** Generate standardized company spec sheets (Word/PDF).
- **Lifecycle:** Track product status (New -> Dev -> Mass Production -> EOL).

## 2. High-Level Architecture (Microservices / Modular Monolith)

### Frontend (Client)
- **Tech:** React (Vite) + Tailwind CSS (for UI)
- **Features:**
  - File Upload (Drag & Drop)
  - Parameter Review Grid (Data Grid)
  - Template Selector
  - PDF Preview
  - User Dashboard (Task List)

### Backend (API Server)
- **Tech:** Python (FastAPI)
- **Modules:**
  - **Auth Service:** User login/roles (JWT).
  - **Parser Service:** Extract data from uploaded docs (PDF/Word).
    - *Libs:* `pdfplumber`, `python-docx`, `PyMuPDF`.
  - **Spec Generator:** Fill templates with data.
    - *Libs:* `docxtemplater`, `python-docx`.
  - **PLM Service:** Manage product lifecycle states & history.

### Database
- **Tech:** PostgreSQL (Relational Data)
- **Schema:**
  - `Users` (id, role)
  - `Products` (id, status, version)
  - `Specs` (product_id, parameters_json, source_file_path)
  - `Templates` (id, file_path, type)

### File Storage
- **Local / S3 Compatible:** Store uploaded source files and generated outputs.

## 3. Workflow (User Journey)

1.  **Upload:** User uploads a competitor PDF.
2.  **Parse:** Backend extracts key-value pairs (Model, Voltage, Power...).
3.  **Review (Human-in-the-Loop):** User sees a form pre-filled with extracted data.
    - User corrects errors.
    - User adds missing info.
4.  **Generate:** User selects a template (e.g., "Standard LED Driver Spec").
5.  **Output:** System generates a Word doc with the company logo and formatted data.
6.  **Approval (PLM):** Manager reviews and approves -> Status: "Released".

## 4. Next Steps (MVP Plan)
1.  **Phase 1:** Basic upload & template generation (Manual input).
2.  **Phase 2:** PDF Parsing integration (Automated extraction).
3.  **Phase 3:** User roles & approval workflow.
