from sqlmodel import Session, create_engine, select
import sys
import os

# Add current directory to path
sys.path.append(os.getcwd())

from backend.models import Product, ProductImage

engine = create_engine('sqlite:////Users/terrybot/spec-plm-tool/spec_tool.db')

def add_curves():
    with Session(engine) as session:
        product = session.exec(select(Product).where(Product.model_name == "B2M006120Y")).first()
        if not product:
            print("Product not found")
            return

        curve_dir = "/Users/terrybot/spec-plm-tool/extracted_basic/images/curves"
        files = sorted([f for f in os.listdir(curve_dir) if f.endswith(".png")])
        
        images = []
        for i, filename in enumerate(files):
            img = ProductImage(
                product_id=product.id,
                title=f"Characteristic Curve {i+1}",
                file_path=os.path.join(curve_dir, filename),
                image_type="curve"
            )
            images.append(img)
        
        session.add_all(images)
        session.commit()
        print(f"Added {len(images)} curves to B2M006120Y")

if __name__ == "__main__":
    add_curves()
