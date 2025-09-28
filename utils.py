from datetime import datetime, timedelta
from typing import List, Dict
from models import Medicine

class InventoryUtils:
    """Utility functions for inventory management"""
    
    @staticmethod
    def validate_medicine_data(medicine_dict: Dict) -> List[str]:
        """Validate medicine data and return list of errors"""
        errors = []
        
        required_fields = ['name', 'brand', 'category', 'dosage', 'unit_price', 
                          'quantity_in_stock', 'expiry_date', 'supplier', 'batch_number']
        
        for field in required_fields:
            if field not in medicine_dict or not medicine_dict[field]:
                errors.append(f"{field} is required")
        
        # Validate numeric fields
        if 'unit_price' in medicine_dict:
            try:
                float(medicine_dict['unit_price'])
                if float(medicine_dict['unit_price']) < 0:
                    errors.append("Unit price must be positive")
            except (ValueError, TypeError):
                errors.append("Unit price must be a valid number")
        
        if 'quantity_in_stock' in medicine_dict:
            try:
                int(medicine_dict['quantity_in_stock'])
                if int(medicine_dict['quantity_in_stock']) < 0:
                    errors.append("Quantity in stock must be non-negative")
            except (ValueError, TypeError):
                errors.append("Quantity in stock must be a valid integer")
        
        # Validate date format
        if 'expiry_date' in medicine_dict and medicine_dict['expiry_date']:
            try:
                datetime.strptime(medicine_dict['expiry_date'], "%Y-%m-%d")
            except ValueError:
                errors.append("Expiry date must be in YYYY-MM-DD format")
        
        return errors
    
    @staticmethod
    def format_currency(amount: float) -> str:
        """Format currency amount"""
        return f"${amount:.2f}"
    
    @staticmethod
    def format_date(date_string: str) -> str:
        """Format date string for display"""
        try:
            date_obj = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
            return date_obj.strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            return date_string
    
    @staticmethod
    def get_expiry_status(expiry_date: str) -> str:
        """Get expiry status of medicine"""
        try:
            expiry = datetime.strptime(expiry_date, "%Y-%m-%d")
            today = datetime.now()
            days_until_expiry = (expiry - today).days
            
            if days_until_expiry < 0:
                return "EXPIRED"
            elif days_until_expiry <= 30:
                return "EXPIRES_SOON"
            else:
                return "VALID"
        except ValueError:
            return "INVALID_DATE"
    
    @staticmethod
    def get_stock_status(quantity: int, threshold: int = 10) -> str:
        """Get stock status"""
        if quantity == 0:
            return "OUT_OF_STOCK"
        elif quantity <= threshold:
            return "LOW_STOCK"
        else:
            return "IN_STOCK"
    
    @staticmethod
    def calculate_total_value(medicines: List[Medicine]) -> float:
        """Calculate total inventory value"""
        total = 0.0
        for medicine in medicines:
            total += medicine.unit_price * medicine.quantity_in_stock
        return total
    
    @staticmethod
    def get_medicines_expiring_soon(medicines: List[Medicine], days: int = 30) -> List[Medicine]:
        """Get medicines expiring within specified days"""
        expiring_soon = []
        cutoff_date = datetime.now() + timedelta(days=days)
        
        for medicine in medicines:
            try:
                expiry_date = datetime.strptime(medicine.expiry_date, "%Y-%m-%d")
                if expiry_date <= cutoff_date:
                    expiring_soon.append(medicine)
            except ValueError:
                continue
        
        return expiring_soon
    
    @staticmethod
    def generate_inventory_report(medicines: List[Medicine]) -> Dict:
        """Generate basic inventory report"""
        total_medicines = len(medicines)
        total_value = InventoryUtils.calculate_total_value(medicines)
        
        out_of_stock = len([m for m in medicines if m.quantity_in_stock == 0])
        low_stock = len([m for m in medicines if m.is_low_stock() and m.quantity_in_stock > 0])
        expired = len([m for m in medicines if m.is_expired()])
        expiring_soon = len(InventoryUtils.get_medicines_expiring_soon(medicines))
        
        # Category breakdown
        categories = {}
        for medicine in medicines:
            if medicine.category not in categories:
                categories[medicine.category] = 0
            categories[medicine.category] += 1
        
        return {
            'total_medicines': total_medicines,
            'total_value': total_value,
            'out_of_stock': out_of_stock,
            'low_stock': low_stock,
            'expired': expired,
            'expiring_soon': expiring_soon,
            'categories': categories
        }
    
    @staticmethod
    def print_medicine_table(medicines: List[Medicine]):
        """Print medicines in a formatted table"""
        if not medicines:
            print("No medicines found.")
            return
        
        # Headers
        headers = ["ID", "Name", "Brand", "Category", "Stock", "Price", "Expiry", "Status"]
        
        # Calculate column widths
        col_widths = [len(h) for h in headers]
        
        for medicine in medicines:
            row_data = [
                str(medicine.id or "N/A"),
                medicine.name[:20],
                medicine.brand[:15],
                medicine.category[:15],
                str(medicine.quantity_in_stock),
                f"${medicine.unit_price:.2f}",
                medicine.expiry_date,
                InventoryUtils.get_expiry_status(medicine.expiry_date)
            ]
            
            for i, data in enumerate(row_data):
                col_widths[i] = max(col_widths[i], len(str(data)))
        
        # Print table
        header_row = " | ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
        print(header_row)
        print("-" * len(header_row))
        
        for medicine in medicines:
            row_data = [
                str(medicine.id or "N/A").ljust(col_widths[0]),
                medicine.name[:20].ljust(col_widths[1]),
                medicine.brand[:15].ljust(col_widths[2]),
                medicine.category[:15].ljust(col_widths[3]),
                str(medicine.quantity_in_stock).ljust(col_widths[4]),
                f"${medicine.unit_price:.2f}".ljust(col_widths[5]),
                medicine.expiry_date.ljust(col_widths[6]),
                InventoryUtils.get_expiry_status(medicine.expiry_date).ljust(col_widths[7])
            ]
            print(" | ".join(row_data))