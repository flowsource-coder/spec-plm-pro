# Technical Design Document: Spec & PLM Tool

## 1. Introduction
This document outlines the technical architecture for the **Product Specification & Lifecycle Management Tool**. The system allows teams to collaboratively manage product data, generate standardized specification sheets (Word/PDF) based on templates, and track product lifecycles across different categories (e.g., IGBT Modules, Discretes, Wafers).

## 2. System Architecture

### 2.1 Technology Stack
- **Frontend:**
  - **Framework:** React (Vite)
  - **UI Library:** Tailwind CSS + Headless UI / Shadcn UI
  - **Rich Text Editor:** Quill.js or Tiptap (Must support subscripts/superscripts for units like $R_{th(j-c)}$, $mm^2$)
  - **State Management:** TanStack Query (React Query)
- **Backend:**
  - **Framework:** Python FastAPI (High performance, easy doc processing)
  - **ORM:** SQLAlchemy or Tortoise ORM (Async)
  - **Doc Processing:** `python-docx` (Word manipulation), `docxtemplater` equivalent, `pdfplumber` (PDF parsing)
- **Database:** PostgreSQL (Relational data, JSONB support for dynamic schemas)
- **Storage:** Local filesystem (MVP) -> S3 Compatible (Production)

### 2.2 High-Level Diagram
```mermaid
graph TD
    Client[Web Browser (React)] <--> API[FastAPI Gateway]
    API <--> DB[(PostgreSQL)]
    API <--> Storage[File Storage (Templates/Docs)]
    API --> Parser[PDF/Word Parser Service]
    API --> Generator[Spec Generator Service]
```

## 3. Database Schema Design

### 3.1 Users & Auth
- **`users`**
  - `id` (UUID)
  - `email` (String, Unique)
  - `password_hash` (String)
  - `role` (Enum: ADMIN, ENGINEER, SALES, VIEWER)
  - `created_at`

### 3.2 Product Categories (The "Class" System)
Different products need different parameters.
- **`categories`**
  - `id` (Int)
  - `name` (String) -- e.g., "IGBT Module", "MOSFET Discrete"
  - `schema_def` (JSONB) -- Defines required fields (form config).
    - *Example:* `[{"key": "vces", "label": "Vces", "type": "number", "unit": "V"}, ...]`
  - `default_template_id` (FK -> templates.id)

### 3.3 Products (The "Instances")
- **`products`**
  - `id` (UUID)
  - `category_id` (FK -> categories.id)
  - `model_name` (String) -- e.g., "M1234-A"
  - `status` (Enum: DRAFT, DEV, QUALIFICATION, MASS_PROD, EOL)
  - `current_version` (String) -- e.g., "v1.2"
  - `data` (JSONB) -- The current live parameters.
    - *Example:* `{"vces": 1200, "ic": 50, "package": "TO-247"}`
  - `created_by` (FK -> users.id)
  - `updated_at`

### 3.4 Templates
- **`templates`**
  - `id` (Int)
  - `name` (String)
  - `file_path` (String) -- Path to .docx file on disk
  - `category_id` (FK) -- Which category uses this?
  - `version` (Int)

### 3.5 Revisions (Version Control)
Every time a spec is "Generated" or "Snapshot" is taken.
- **`revisions`**
  - `id` (UUID)
  - `product_id` (FK -> products.id)
  - `version_label` (String) -- "v1.0", "v1.1"
  - `snapshot_data` (JSONB) -- Copy of `products.data` at that moment
  - `generated_file_path` (String) -- Path to the generated PDF/Docx
  - `created_by` (FK -> users.id)
  - `created_at`

## 4. Key Workflows & API Design

### 4.1 Product Creation & Parsing
- `POST /api/upload/parse`
  - **Input:** File (PDF/Word), CategoryID
  - **Logic:** Extract text, try to match keys defined in `categories.schema_def`.
  - **Output:** JSON object with guessed parameters.
- `POST /api/products`
  - **Input:** `category_id`, `model_name`, `initial_data` (JSON)
  - **Logic:** Create new product entry.

### 4.2 Collaborative Editing
- `GET /api/products/{id}`
- `PATCH /api/products/{id}`
  - **Input:** `data` (Partial JSON), `status`
  - **Logic:** Update fields. Store "Last Modified By".
  - **Frontend:** Rich text editor for specific fields (e.g., Description, Notes) to handle $T_j$, $R_{th}$.

### 4.3 Spec Generation (The Core)
- `POST /api/products/{id}/generate`
  - **Input:** `template_id` (Optional override), `version_label` (e.g., "v1.2")
  - **Logic:**
    1. Fetch `products.data`.
    2. Load Docx Template.
    3. Replace placeholders `{{vces}}` -> `1200`.
    4. Render Rich Text HTML to Word XML (for subscripts).
    5. Save generated file.
    6. Create entry in `revisions` table.
  - **Output:** Download URL.

### 4.4 Publishing to Company Website (CMS Integration)
- **Goal:** Push approved specs to the public website.
- **Workflow:**
  1. Status change to `RELEASED`.
  2. Trigger `POST /api/products/{id}/publish`.
  3. **Option A (API Push):** If website has API, send JSON data + PDF URL.
  4. **Option B (File Drop):** Copy generated PDF to public web server folder.
  5. **Option C (Headless CMS):** Update Strapi/Contentful entry.
- **Metadata:**
  - `seo_title`
  - `seo_description`
  - `publish_date`


1.  **Setup:** FastAPI project, Postgres DB, React scaffolding.
2.  **Category & Product CRUD:** Define "IGBT" category, create a product, save JSON data.
3.  **Template Engine:** Upload a .docx with `{{tags}}`, generate a file with Python.
4.  **Frontend Editor:** Integrate Quill/Tiptap, connect to Product API.
5.  **Refinement:** Add PDF parsing logic (Phase 2).

## 6. Security & Deployment
- **Auth:** OAuth2 with Password Flow (JWT Tokens).
- **Deployment:** Docker Compose (FastAPI + Postgres + Nginx).
