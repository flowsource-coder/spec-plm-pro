from sqlmodel import Session, create_engine
import sys
import os

# Add current directory to path
sys.path.append(os.getcwd())

from backend.models import Category

engine = create_engine('sqlite:////Users/terrybot/spec-plm-tool/spec_tool.db')

with Session(engine) as session:
    cat = Category(name="SiC MOSFET", schema_def={})
    session.add(cat)
    session.commit()
    session.refresh(cat)
    print(f"Created category: {cat.name} with ID: {cat.id}")
