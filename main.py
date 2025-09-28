#!/usr/bin/env python3
"""
Medicine Inventory Management System
Main application entry point
"""

from crud import MedicineCRUD
from models import Medicine
from utils import InventoryUtils

class MedicineInventoryApp:
    """Main application class for Medicine Inventory Management"""
    
    def __init__(self):
        self.crud = MedicineCRUD()
        self.utils = InventoryUtils()
    
    def display_menu(self):
        """Display main menu options"""
        print("\n" + "="*50)
        print("   MEDICINE INVENTORY MANAGEMENT SYSTEM")
        print("="*50)
        print("1. Add Medicine")
        print("2. View All Medicines")
        print("3. Search Medicine")
        print("4. Update Medicine")
        print("5. Delete Medicine")
        print("6. Update Stock")
        print("7. View Low Stock")
        print("8. Inventory Report")
        print("9. Exit")
        print("-"*50)
    
    def get_medicine_input(self) -> Medicine:
        """Get medicine details from user input"""
        print("\nEnter Medicine Details:")
        
        name = input("Name: ").strip()
        brand = input("Brand: ").strip()
        category = input("Category: ").strip()
        dosage = input("Dosage: ").strip()
        
        while True:
            try:
                unit_price = float(input("Unit Price: $"))
                if unit_price < 0:
                    print("Price must be positive. Please try again.")
                    continue
                break
            except ValueError:
                print("Invalid price. Please enter a number.")
        
        while True:
            try:
                quantity = int(input("Quantity in Stock: "))
                if quantity < 0:
                    print("Quantity must be non-negative. Please try again.")
                    continue
                break
            except ValueError:
                print("Invalid quantity. Please enter a whole number.")
        
        while True:
            expiry_date = input("Expiry Date (YYYY-MM-DD): ").strip()
            if self.utils.validate_medicine_data({'expiry_date': expiry_date}):
                print("Invalid date format. Please use YYYY-MM-DD.")
                continue
            break
        
        supplier = input("Supplier: ").strip()
        batch_number = input("Batch Number: ").strip()
        
        return Medicine(
            name=name,
            brand=brand,
            category=category,
            dosage=dosage,
            unit_price=unit_price,
            quantity_in_stock=quantity,
            expiry_date=expiry_date,
            supplier=supplier,
            batch_number=batch_number
        )
    
    def add_medicine(self):
        """Add new medicine to inventory"""
        try:
            medicine = self.get_medicine_input()
            medicine_id = self.crud.create_medicine(medicine)
            
            if medicine_id:
                print(f"\n✅ Medicine added successfully with ID: {medicine_id}")
            else:
                print("\n❌ Failed to add medicine")
        except KeyboardInterrupt:
            print("\n⚠️ Operation cancelled")
    
    def view_all_medicines(self):
        """Display all medicines"""
        medicines = self.crud.get_all_medicines()
        print(f"\n📋 Total Medicines: {len(medicines)}")
        self.utils.print_medicine_table(medicines)
    
    def search_medicine(self):
        """Search for medicines"""
        search_term = input("\nEnter search term (name/brand/category): ").strip()
        if not search_term:
            print("⚠️ Please enter a search term")
            return
        
        medicines = self.crud.search_medicines(search_term)
        print(f"\n🔍 Found {len(medicines)} medicine(s) matching '{search_term}':")
        self.utils.print_medicine_table(medicines)
    
    def update_medicine(self):
        """Update medicine details"""
        try:
            medicine_id = int(input("\nEnter Medicine ID to update: "))
            existing_medicine = self.crud.get_medicine_by_id(medicine_id)
            
            if not existing_medicine:
                print(f"❌ Medicine with ID {medicine_id} not found")
                return
            
            print(f"\nCurrent details for Medicine ID {medicine_id}:")
            self.utils.print_medicine_table([existing_medicine])
            
            print("\nEnter new details (press Enter to keep current value):")
            updated_medicine = self.get_medicine_input()
            
            if self.crud.update_medicine(medicine_id, updated_medicine):
                print("✅ Medicine updated successfully")
            else:
                print("❌ Failed to update medicine")
                
        except ValueError:
            print("❌ Invalid Medicine ID")
        except KeyboardInterrupt:
            print("\n⚠️ Operation cancelled")
    
    def delete_medicine(self):
        """Delete medicine from inventory"""
        try:
            medicine_id = int(input("\nEnter Medicine ID to delete: "))
            medicine = self.crud.get_medicine_by_id(medicine_id)
            
            if not medicine:
                print(f"❌ Medicine with ID {medicine_id} not found")
                return
            
            print(f"\nMedicine to delete:")
            self.utils.print_medicine_table([medicine])
            
            confirm = input("\nAre you sure you want to delete this medicine? (y/N): ").lower()
            if confirm == 'y':
                if self.crud.delete_medicine(medicine_id):
                    print("✅ Medicine deleted successfully")
                else:
                    print("❌ Failed to delete medicine")
            else:
                print("⚠️ Deletion cancelled")
                
        except ValueError:
            print("❌ Invalid Medicine ID")
        except KeyboardInterrupt:
            print("\n⚠️ Operation cancelled")
    
    def update_stock(self):
        """Update medicine stock quantity"""
        try:
            medicine_id = int(input("\nEnter Medicine ID: "))
            medicine = self.crud.get_medicine_by_id(medicine_id)
            
            if not medicine:
                print(f"❌ Medicine with ID {medicine_id} not found")
                return
            
            print(f"\nCurrent stock for '{medicine.name}': {medicine.quantity_in_stock}")
            
            new_quantity = int(input("Enter new quantity: "))
            if new_quantity < 0:
                print("❌ Quantity must be non-negative")
                return
            
            if self.crud.update_stock(medicine_id, new_quantity):
                print(f"✅ Stock updated to {new_quantity}")
            else:
                print("❌ Failed to update stock")
                
        except ValueError:
            print("❌ Invalid input")
        except KeyboardInterrupt:
            print("\n⚠️ Operation cancelled")
    
    def view_low_stock(self):
        """View medicines with low stock"""
        try:
            threshold = int(input("\nEnter low stock threshold (default 10): ") or "10")
        except ValueError:
            threshold = 10
        
        low_stock_medicines = self.crud.get_low_stock_medicines(threshold)
        print(f"\n⚠️ Medicines with stock ≤ {threshold}:")
        self.utils.print_medicine_table(low_stock_medicines)
    
    def show_inventory_report(self):
        """Show inventory summary report"""
        medicines = self.crud.get_all_medicines()
        report = self.utils.generate_inventory_report(medicines)
        
        print("\n📊 INVENTORY REPORT")
        print("="*40)
        print(f"Total Medicines: {report['total_medicines']}")
        print(f"Total Inventory Value: {self.utils.format_currency(report['total_value'])}")
        print(f"Out of Stock: {report['out_of_stock']}")
        print(f"Low Stock: {report['low_stock']}")
        print(f"Expired: {report['expired']}")
        print(f"Expiring Soon: {report['expiring_soon']}")
        
        print("\nCategory Breakdown:")
        for category, count in report['categories'].items():
            print(f"  {category}: {count}")
    
    def run(self):
        """Main application loop"""
        print("Welcome to Medicine Inventory Management System!")
        
        while True:
            try:
                self.display_menu()
                choice = input("Enter your choice (1-9): ").strip()
                
                if choice == '1':
                    self.add_medicine()
                elif choice == '2':
                    self.view_all_medicines()
                elif choice == '3':
                    self.search_medicine()
                elif choice == '4':
                    self.update_medicine()
                elif choice == '5':
                    self.delete_medicine()
                elif choice == '6':
                    self.update_stock()
                elif choice == '7':
                    self.view_low_stock()
                elif choice == '8':
                    self.show_inventory_report()
                elif choice == '9':
                    print("\n👋 Thank you for using Medicine Inventory Management System!")
                    break
                else:
                    print("\n❌ Invalid choice. Please select 1-9.")
                
                input("\nPress Enter to continue...")
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ An error occurred: {e}")
                input("Press Enter to continue...")

def main():
    """Main function"""
    app = MedicineInventoryApp()
    app.run()

if __name__ == "__main__":
    main()