"""
Optimized Table Extraction from PDF
Combines Camelot and Tabula for best results
"""

import os
import subprocess
from typing import List, Dict

# Set Java path for subprocess
os.environ['JAVA_HOME'] = '/opt/homebrew/opt/openjdk@17'
os.environ['PATH'] = f"/opt/homebrew/opt/openjdk@17/bin:{os.environ.get('PATH', '')}"

import fitz  # PyMuPDF
import pandas as pd


def extract_tables_camelot(pdf_path: str, pages: str = 'all') -> List[Dict]:
    """
    Extract tables using Camelot (lattice + stream)
    
    Args:
        pdf_path: Path to PDF file
        pages: Page range (e.g., '1-3', '4', 'all')
    
    Returns:
        List of extracted tables with metadata
    """
    import camelot
    
    tables_data = []
    
    # Try lattice mode first (for tables with lines)
    try:
        lattice_tables = camelot.read_pdf(
            pdf_path, 
            pages=pages, 
            flavor='lattice'
        )
        
        for i, table in enumerate(lattice_tables):
            if table.shape[0] >= 2 and table.shape[1] >= 2:
                tables_data.append({
                    'source': 'camelot_lattice',
                    'page': table.pages[0] if hasattr(table, 'pages') else 0,
                    'table_num': i + 1,
                    'shape': table.shape,
                    'data': table.df,
                    'accuracy': getattr(table, 'accuracy', None)
                })
    except Exception as e:
        print(f"Camelot lattice error: {e}")
    
    # Try stream mode (for tables without lines)
    try:
        stream_tables = camelot.read_pdf(
            pdf_path,
            pages=pages,
            flavor='stream'
        )
        
        for i, table in enumerate(stream_tables):
            if table.shape[0] >= 2 and table.shape[1] >= 2:
                tables_data.append({
                    'source': 'camelot_stream',
                    'page': table.pages[0] if hasattr(table, 'pages') else 0,
                    'table_num': i + 1,
                    'shape': table.shape,
                    'data': table.df,
                    'accuracy': getattr(table, 'accuracy', None)
                })
    except Exception as e:
        print(f"Camelot stream error: {e}")
    
    return tables_data


def extract_tables_tabula(pdf_path: str, pages: List[int] = None) -> List[Dict]:
    """
    Extract tables using Tabula
    
    Args:
        pdf_path: Path to PDF file
        pages: List of page numbers (1-indexed)
    
    Returns:
        List of extracted tables
    """
    import tabula
    
    tables_data = []
    
    if pages is None:
        # Get all pages
        doc = fitz.open(pdf_path)
        pages = list(range(1, len(doc) + 1))
        doc.close()
    
    for page in pages:
        try:
            # Try stream mode first
            tables = tabula.read_pdf(
                pdf_path, 
                pages=str(page),
                stream=True
            )
            
            for i, df in enumerate(tables):
                if df.shape[0] >= 2 and df.shape[1] >= 2:
                    tables_data.append({
                        'source': 'tabula_stream',
                        'page': page,
                        'table_num': i + 1,
                        'shape': df.shape,
                        'data': df
                    })
        except Exception as e:
            print(f"Tabula error on page {page}: {e}")
    
    return tables_data


def extract_all_tables(pdf_path: str, max_pages: int = 10) -> List[Dict]:
    """
    Extract tables using all available methods and combine results
    
    Args:
        pdf_path: Path to PDF file
        max_pages: Maximum number of pages to process
    
    Returns:
        Deduplicated list of extracted tables
    """
    all_tables = []
    
    # Get page range
    doc = fitz.open(pdf_path)
    num_pages = min(len(doc), max_pages)
    doc.close()
    page_range = ','.join(str(i) for i in range(1, num_pages + 1))
    
    # Extract with Camelot
    print("Extracting with Camelot...")
    camelot_tables = extract_tables_camelot(pdf_path, page_range)
    all_tables.extend(camelot_tables)
    
    # Extract with Tabula
    print("Extracting with Tabula...")
    tabula_tables = extract_tables_tabula(pdf_path, list(range(1, num_pages + 1)))
    all_tables.extend(tabula_tables)
    
    # Deduplicate by similarity
    print(f"Found {len(all_tables)} tables total, deduplicating...")
    unique_tables = deduplicate_tables(all_tables)
    
    return unique_tables


def deduplicate_tables(tables: List[Dict], similarity_threshold: float = 0.8) -> List[Dict]:
    """
    Remove duplicate tables based on content similarity
    """
    unique = []
    
    for table in tables:
        is_duplicate = False
        
        for existing in unique:
            # Check if same page and similar shape
            if table['page'] == existing['page']:
                shape_sim = min(table['shape'][0], existing['shape'][0]) / max(table['shape'][0], existing['shape'][0])
                if shape_sim > similarity_threshold:
                    is_duplicate = True
                    break
        
        if not is_duplicate:
            unique.append(table)
    
    return unique


def tables_to_structured_data(tables: List[Dict]) -> List[Dict]:
    """
    Convert tables to structured format suitable for Word generation
    """
    structured = []
    
    for table in tables:
        df = table['data']
        
        # Clean up the dataframe
        df_clean = df.fillna('')
        
        # Convert to list of lists
        rows = df_clean.values.tolist()
        
        # Filter out empty rows
        rows = [r for r in rows if any(str(c).strip() for c in r)]
        
        if rows:
            structured.append({
                'type': 'table',
                'page': table['page'],
                'source': table['source'],
                'rows': rows,
                'num_cols': len(rows[0]) if rows else 0,
                'num_rows': len(rows)
            })
    
    return structured


if __name__ == "__main__":
    import fitz
    
    # Test with sample PDF
    pdf_path = "/Users/terrybot/.openclaw/media/inbound/file_151---04190104-f15f-4514-98d2-16041cf69b35.pdf"
    
    print("=" * 60)
    print("Optimized Table Extraction Test")
    print("=" * 60)
    
    # Extract all tables
    tables = extract_all_tables(pdf_path, max_pages=5)
    
    print(f"\nTotal unique tables: {len(tables)}")
    
    # Show summary
    for i, t in enumerate(tables[:10]):
        print(f"\nTable {i+1}: Page {t['page']}, {t['source']}, {t['shape'][0]}x{t['shape'][1]}")
        # Show first few rows
        print(t['data'].head(2).to_string())
