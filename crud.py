from typing import List, Optional
from datetime import datetime
from database import Database
from models import Medicine

class MedicineCRUD:
    """CRUD operations for Medicine inventory"""
    
    def __init__(self, db_path: str = "medicine_inventory.db"):
        self.db = Database(db_path)
    
    def create_medicine(self, medicine: Medicine) -> Optional[int]:
        """Create a new medicine record"""
        medicine.updated_at = datetime.now().isoformat()
        
        query = '''
            INSERT INTO medicines (name, brand, category, dosage, unit_price, 
                                 quantity_in_stock, expiry_date, supplier, 
                                 batch_number, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        
        params = (
            medicine.name, medicine.brand, medicine.category, medicine.dosage,
            medicine.unit_price, medicine.quantity_in_stock, medicine.expiry_date,
            medicine.supplier, medicine.batch_number, medicine.created_at,
            medicine.updated_at
        )
        
        cursor = self.db.execute_query(query, params)
        if cursor:
            return cursor.lastrowid
        return None
    
    def get_medicine_by_id(self, medicine_id: int) -> Optional[Medicine]:
        """Get medicine by ID"""
        query = "SELECT * FROM medicines WHERE id = ?"
        row = self.db.fetch_one(query, (medicine_id,))
        
        if row:
            return Medicine(
                id=row['id'],
                name=row['name'],
                brand=row['brand'],
                category=row['category'],
                dosage=row['dosage'],
                unit_price=row['unit_price'],
                quantity_in_stock=row['quantity_in_stock'],
                expiry_date=row['expiry_date'],
                supplier=row['supplier'],
                batch_number=row['batch_number'],
                created_at=row['created_at'],
                updated_at=row['updated_at']
            )
        return None
    
    def get_all_medicines(self) -> List[Medicine]:
        """Get all medicines"""
        query = "SELECT * FROM medicines ORDER BY name"
        rows = self.db.fetch_all(query)
        
        medicines = []
        for row in rows:
            medicine = Medicine(
                id=row['id'],
                name=row['name'],
                brand=row['brand'],
                category=row['category'],
                dosage=row['dosage'],
                unit_price=row['unit_price'],
                quantity_in_stock=row['quantity_in_stock'],
                expiry_date=row['expiry_date'],
                supplier=row['supplier'],
                batch_number=row['batch_number'],
                created_at=row['created_at'],
                updated_at=row['updated_at']
            )
            medicines.append(medicine)
        
        return medicines
    
    def update_medicine(self, medicine_id: int, medicine: Medicine) -> bool:
        """Update medicine record"""
        medicine.updated_at = datetime.now().isoformat()
        
        query = '''
            UPDATE medicines 
            SET name=?, brand=?, category=?, dosage=?, unit_price=?,
                quantity_in_stock=?, expiry_date=?, supplier=?, 
                batch_number=?, updated_at=?
            WHERE id=?
        '''
        
        params = (
            medicine.name, medicine.brand, medicine.category, medicine.dosage,
            medicine.unit_price, medicine.quantity_in_stock, medicine.expiry_date,
            medicine.supplier, medicine.batch_number, medicine.updated_at,
            medicine_id
        )
        
        cursor = self.db.execute_query(query, params)
        return cursor is not None and cursor.rowcount > 0
    
    def delete_medicine(self, medicine_id: int) -> bool:
        """Delete medicine record"""
        query = "DELETE FROM medicines WHERE id = ?"
        cursor = self.db.execute_query(query, (medicine_id,))
        return cursor is not None and cursor.rowcount > 0
    
    def search_medicines(self, search_term: str) -> List[Medicine]:
        """Search medicines by name, brand, or category"""
        query = '''
            SELECT * FROM medicines 
            WHERE name LIKE ? OR brand LIKE ? OR category LIKE ?
            ORDER BY name
        '''
        search_pattern = f"%{search_term}%"
        rows = self.db.fetch_all(query, (search_pattern, search_pattern, search_pattern))
        
        medicines = []
        for row in rows:
            medicine = Medicine(
                id=row['id'],
                name=row['name'],
                brand=row['brand'],
                category=row['category'],
                dosage=row['dosage'],
                unit_price=row['unit_price'],
                quantity_in_stock=row['quantity_in_stock'],
                expiry_date=row['expiry_date'],
                supplier=row['supplier'],
                batch_number=row['batch_number'],
                created_at=row['created_at'],
                updated_at=row['updated_at']
            )
            medicines.append(medicine)
        
        return medicines
    
    def get_low_stock_medicines(self, threshold: int = 10) -> List[Medicine]:
        """Get medicines with low stock"""
        query = "SELECT * FROM medicines WHERE quantity_in_stock <= ? ORDER BY quantity_in_stock"
        rows = self.db.fetch_all(query, (threshold,))
        
        medicines = []
        for row in rows:
            medicine = Medicine(
                id=row['id'],
                name=row['name'],
                brand=row['brand'],
                category=row['category'],
                dosage=row['dosage'],
                unit_price=row['unit_price'],
                quantity_in_stock=row['quantity_in_stock'],
                expiry_date=row['expiry_date'],
                supplier=row['supplier'],
                batch_number=row['batch_number'],
                created_at=row['created_at'],
                updated_at=row['updated_at']
            )
            medicines.append(medicine)
        
        return medicines
    
    def update_stock(self, medicine_id: int, new_quantity: int) -> bool:
        """Update medicine stock quantity"""
        query = '''
            UPDATE medicines 
            SET quantity_in_stock = ?, updated_at = ?
            WHERE id = ?
        '''
        updated_at = datetime.now().isoformat()
        cursor = self.db.execute_query(query, (new_quantity, updated_at, medicine_id))
        return cursor is not None and cursor.rowcount > 0