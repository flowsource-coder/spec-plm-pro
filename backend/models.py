from typing import Optional, List, Dict, Any
from sqlmodel import Field, SQLModel, Relationship
from sqlalchemy import JSON, Column
from datetime import datetime
from uuid import UUID, uuid4

class CategoryBase(SQLModel):
    name: str = Field(index=True)
    schema_def: Dict[str, Any] = Field(default={}, sa_column=Column(JSON)) 

class Category(CategoryBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    products: List["Product"] = Relationship(back_populates="category")
    templates: List["Template"] = Relationship(back_populates="category")

class TemplateBase(SQLModel):
    name: str
    file_path: str
    version: int = 1

class Template(TemplateBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    category_id: int = Field(foreign_key="category.id")
    category: Optional[Category] = Relationship(back_populates="templates")

class ProductBase(SQLModel):
    model_name: str = Field(index=True)
    status: str = Field(default="DRAFT") 
    current_version: str = Field(default="v1.0")
    data: Dict[str, Any] = Field(default={}, sa_column=Column(JSON)) 

class ProductImage(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: UUID = Field(foreign_key="product.id")
    title: str
    file_path: str
    image_type: str = Field(default="curve") # 'curve', 'product', 'diagram', 'outline'
    created_at: datetime = Field(default_factory=datetime.utcnow)
    product: "Product" = Relationship(back_populates="images")

class ChangeLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: UUID = Field(foreign_key="product.id")
    version: str
    date: str
    changes: str
    product: "Product" = Relationship(back_populates="changelogs")

class Product(ProductBase, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    category_id: int = Field(foreign_key="category.id")
    category: Optional[Category] = Relationship(back_populates="products")
    revisions: List["Revision"] = Relationship(back_populates="product", sa_relationship_kwargs={"cascade": "all, delete-orphan"})
    images: List[ProductImage] = Relationship(back_populates="product", sa_relationship_kwargs={"cascade": "all, delete-orphan"})
    changelogs: List[ChangeLog] = Relationship(back_populates="product", sa_relationship_kwargs={"cascade": "all, delete-orphan"})
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class ProductRead(ProductBase):
    id: UUID
    category_id: int
    created_at: datetime
    updated_at: datetime
    images: List[ProductImage] = []
    changelogs: List[ChangeLog] = []

class CompanyInfo(SQLModel, table=True):
    id: Optional[int] = Field(default=1, primary_key=True)
    company_name: str = Field(default="AT ELECTRONICS HONGKONG LIMITED")
    logo_path: Optional[str] = Field(default=None)
    contact_email: str = Field(default="support@at-semi.com")
    website: str = Field(default="www.at-semi.com")
    address: str = Field(default="Hong Kong")

class Revision(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    product_id: UUID = Field(foreign_key="product.id")
    product: Optional[Product] = Relationship(back_populates="revisions")
    version_label: str 
    snapshot_data: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    generated_file_path: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
