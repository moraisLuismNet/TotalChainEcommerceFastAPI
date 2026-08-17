from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class CategoryBase(BaseModel):
    Id: Optional[str] = None
    Name: str
    Description: Optional[str] = None
    IsActive: Optional[bool] = True


class CategoryCreate(BaseModel):
    Name: str
    Description: Optional[str] = None
    IsActive: Optional[bool] = True


class CategoryUpdate(BaseModel):
    Name: Optional[str] = None
    Description: Optional[str] = None
    IsActive: Optional[bool] = None


class SubCategoryBase(BaseModel):
    Id: Optional[str] = None
    Name: str
    Description: Optional[str] = None
    CategoryId: str
    IsActive: Optional[bool] = True


class SubCategoryCreate(BaseModel):
    Name: str
    Description: Optional[str] = None
    CategoryId: str
    IsActive: Optional[bool] = True


class SubCategoryUpdate(BaseModel):
    Name: Optional[str] = None
    Description: Optional[str] = None
    CategoryId: Optional[str] = None
    IsActive: Optional[bool] = None


class ReferenceBase(BaseModel):
    Id: Optional[str] = None
    Name: str
    Description: Optional[str] = None
    SubCategoryId: str
    IsActive: Optional[bool] = True


class ProductBase(BaseModel):
    model_config = ConfigDict(extra="ignore")

    Id: Optional[str] = None
    Code: str
    Name: str
    Description: Optional[str] = None
    ImageProduct: Optional[str] = None
    ReferenceId: str
    UnitPrice: Optional[float] = None
    Price: Optional[float] = None
    CostPrice: Optional[float] = None
    MinStock: Optional[int] = 5
    IsActive: Optional[bool] = True
    InitialStock: Optional[int] = 0

    def unit_price(self) -> float:
        return self.UnitPrice if self.UnitPrice is not None else (self.Price or 0)


class ProductUpdate(BaseModel):
    Code: Optional[str] = None
    Name: Optional[str] = None
    Description: Optional[str] = None
    ImageProduct: Optional[str] = None
    ReferenceId: Optional[str] = None
    UnitPrice: Optional[float] = None
    Price: Optional[float] = None
    CostPrice: Optional[float] = None
    MinStock: Optional[int] = None
    IsActive: Optional[bool] = None
    InitialStock: Optional[int] = None


class StockBase(BaseModel):
    Id: Optional[str] = None
    ProductId: str
    Quantity: int
    Warehouse: Optional[str] = "Main Warehouse"
    UpdatedBy: Optional[str] = None


class StockUpdate(BaseModel):
    Quantity: int
    Warehouse: Optional[str] = None


class KardexMovement(BaseModel):
    ProductId: str
    Quantity: int


class KardexCreate(BaseModel):
    ProductCode: str
    MovementType: str
    Quantity: Optional[int] = None
    UnitPrice: Optional[float] = None