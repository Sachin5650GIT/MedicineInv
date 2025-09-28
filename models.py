from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class Medicine:
    """Medicine model class"""
    id: Optional[int] = None
    name: str = ""
    brand: str = ""
    category: str = ""
    dosage: str = ""
    unit_price: float = 0.0
    quantity_in_stock: int = 0
    expiry_date: str = ""
    supplier: str = ""
    batch_number: str = ""
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    
    def __post_init__(self):
        """Set timestamps if not provided"""
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()
        if self.updated_at is None:
            self.updated_at = datetime.now().isoformat()
    
    def to_dict(self):
        """Convert Medicine object to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'brand': self.brand,
            'category': self.category,
            'dosage': self.dosage,
            'unit_price': self.unit_price,
            'quantity_in_stock': self.quantity_in_stock,
            'expiry_date': self.expiry_date,
            'supplier': self.supplier,
            'batch_number': self.batch_number,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        """Create Medicine object from dictionary"""
        return cls(**data)
    
    def is_expired(self) -> bool:
        """Check if medicine is expired"""
        try:
            expiry = datetime.strptime(self.expiry_date, "%Y-%m-%d")
            return expiry < datetime.now()
        except ValueError:
            return False
    
    def is_low_stock(self, threshold: int = 10) -> bool:
        """Check if medicine stock is low"""
        return self.quantity_in_stock <= threshold