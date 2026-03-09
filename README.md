# Product Spec & PLM Tool

## Overview
A tool for managing product lifecycles and generating specification sheets.

## Features

### 1. Specification Sheet Generator
- **Input:** Product parameters (e.g., Model, Voltage, Power, Dimensions).
- **Output:** Word document (.docx) based on a template.
- **Goal:** Automate the creation of technical spec sheets.

### 2. Product Lifecycle Management (PLM)
- **Goal:** Track product status from creation to end-of-life.
- **States:** New -> Development -> Mass Production -> EOL (End of Life).
- **Data:** Store version history and status changes.

## Tech Stack (Proposed)
- **Backend:** Python (FastAPI or Flask) - excellent for document processing.
- **Database:** SQLite (simple, local) or PostgreSQL.
- **Frontend:** Simple Web UI (HTML/JS) for inputting parameters.
