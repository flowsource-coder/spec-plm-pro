from sqlmodel import Session, create_engine, select
import sys
import os

# Add current directory to path
sys.path.append(os.getcwd())

from backend.models import Product

engine = create_engine('sqlite:////Users/terrybot/spec-plm-tool/spec_tool.db')

with Session(engine) as session:
    products = session.exec(select(Product)).all()
    for product in products:
        print(f"Model: {product.model_name}")
        import json
        print(json.dumps(product.data, indent=2, ensure_ascii=False))
        print("-" * 20)
