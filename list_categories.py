from sqlmodel import Session, create_engine, select
import sys
import os

# Add current directory to path
sys.path.append(os.getcwd())

from backend.models import Category

engine = create_engine('sqlite:////Users/terrybot/spec-plm-tool/spec_tool.db')

with Session(engine) as session:
    cats = session.exec(select(Category)).all()
    print([(c.id, c.name) for c in cats])
