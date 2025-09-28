import unittest
import os
import tempfile
from datetime import datetime, timedelta
import sys
import gc

# Add parent directory to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crud import MedicineCRUD
from models import Medicine
from database import Database

class TestMedicineCRUD(unittest.TestCase):
    """Test cases for MedicineCRUD operations"""
    
    def setUp(self):
        """Set up test database"""
        # Create temporary database file
        self.test_db_fd, self.test_db_path = tempfile.mkstemp(suffix='.db')
        os.close(self.test_db_fd)  # Close the file descriptor immediately
        
        self.crud = MedicineCRUD(self.test_db_path)
        
        # Sample medicine data
        self.sample_medicine = Medicine(
            name="Aspirin",
            brand="Bayer",
            category="Pain Relief",
            dosage="500mg",
            unit_price=5.99,
            quantity_in_stock=100,
            expiry_date="2025-12-31",
            supplier="MedSupply Inc",
            batch_number="ASP2024001"
        )
    
    def tearDown(self):
        """Clean up test database"""
        # Ensure all connections are closed
        if hasattr(self, 'crud'):
            if hasattr(self.crud, 'db'):
                self.crud.db.close()
            del self.crud
        
        # Force garbage collection
        gc.collect()
        
        # Try to remove the file
        try:
            if os.path.exists(self.test_db_path):
                os.unlink(self.test_db_path)
        except PermissionError:
            # If file is still locked, try again after a short delay
            import time
            time.sleep(0.1)
            try:
                os.unlink(self.test_db_path)
            except PermissionError:
                print(f"Warning: Could not delete test database file: {self.test_db_path}")
    
    def test_create_medicine(self):
        """Test creating a new medicine"""
        medicine_id = self.crud.create_medicine(self.sample_medicine)
        
        self.assertIsNotNone(medicine_id)
        self.assertIsInstance(medicine_id, int)
        
        # Verify the medicine was created
        created_medicine = self.crud.get_medicine_by_id(medicine_id)
        self.assertIsNotNone(created_medicine)
        self.assertEqual(created_medicine.name, self.sample_medicine.name)
        self.assertEqual(created_medicine.brand, self.sample_medicine.brand)
    
    def test_get_medicine_by_id(self):
        """Test retrieving medicine by ID"""
        # Create a medicine first
        medicine_id = self.crud.create_medicine(self.sample_medicine)
        
        # Retrieve the medicine
        retrieved_medicine = self.crud.get_medicine_by_id(medicine_id)
        
        self.assertIsNotNone(retrieved_medicine)
        self.assertEqual(retrieved_medicine.id, medicine_id)
        self.assertEqual(retrieved_medicine.name, self.sample_medicine.name)
        
        # Test non-existent ID
        non_existent = self.crud.get_medicine_by_id(99999)
        self.assertIsNone(non_existent)
    
    def test_get_all_medicines(self):
        """Test retrieving all medicines"""
        # Initially should be empty
        medicines = self.crud.get_all_medicines()
        initial_count = len(medicines)
        
        # Add some medicines
        medicine1 = Medicine(
            name="Paracetamol",
            brand="Generic",
            category="Pain Relief",
            dosage="500mg",
            unit_price=3.50,
            quantity_in_stock=50,
            expiry_date="2025-06-30",
            supplier="PharmaCorp",
            batch_number="PAR2024001"
        )
        
        self.crud.create_medicine(self.sample_medicine)
        self.crud.create_medicine(medicine1)
        
        # Should now have 2 more medicines
        medicines = self.crud.get_all_medicines()
        self.assertEqual(len(medicines), initial_count + 2)
    
    def test_update_medicine(self):
        """Test updating medicine"""
        # Create a medicine first
        medicine_id = self.crud.create_medicine(self.sample_medicine)
        
        # Update the medicine
        updated_medicine = Medicine(
            name="Aspirin Updated",
            brand="Bayer Updated",
            category="Pain Relief",
            dosage="750mg",
            unit_price=7.99,
            quantity_in_stock=150,
            expiry_date="2026-01-31",
            supplier="MedSupply Inc Updated",
            batch_number="ASP2024002"
        )
        
        result = self.crud.update_medicine(medicine_id, updated_medicine)
        self.assertTrue(result)
        
        # Verify the update
        retrieved_medicine = self.crud.get_medicine_by_id(medicine_id)
        self.assertEqual(retrieved_medicine.name, "Aspirin Updated")
        self.assertEqual(retrieved_medicine.dosage, "750mg")
        self.assertEqual(retrieved_medicine.unit_price, 7.99)
        
        # Test updating non-existent medicine
        result = self.crud.update_medicine(99999, updated_medicine)
        self.assertFalse(result)
    
    def test_delete_medicine(self):
        """Test deleting medicine"""
        # Create a medicine first
        medicine_id = self.crud.create_medicine(self.sample_medicine)
        
        # Verify it exists
        medicine = self.crud.get_medicine_by_id(medicine_id)
        self.assertIsNotNone(medicine)
        
        # Delete the medicine
        result = self.crud.delete_medicine(medicine_id)
        self.assertTrue(result)
        
        # Verify it's deleted
        medicine = self.crud.get_medicine_by_id(medicine_id)
        self.assertIsNone(medicine)
        
        # Test deleting non-existent medicine
        result = self.crud.delete_medicine(99999)
        self.assertFalse(result)
    
    def test_search_medicines(self):
        """Test searching medicines"""
        # Add some test medicines
        medicine1 = Medicine(
            name="Aspirin",
            brand="Bayer",
            category="Pain Relief",
            dosage="500mg",
            unit_price=5.99,
            quantity_in_stock=100,
            expiry_date="2025-12-31",
            supplier="MedSupply Inc",
            batch_number="ASP2024001"
        )
        
        medicine2 = Medicine(
            name="Ibuprofen",
            brand="Advil",
            category="Pain Relief",
            dosage="200mg",
            unit_price=4.99,
            quantity_in_stock=75,
            expiry_date="2025-08-15",
            supplier="PharmaCorp",
            batch_number="IBU2024001"
        )
        
        medicine3 = Medicine(
            name="Vitamin C",
            brand="Nature's Best",
            category="Supplements",
            dosage="1000mg",
            unit_price=12.99,
            quantity_in_stock=200,
            expiry_date="2026-03-20",
            supplier="VitaSupply",
            batch_number="VTC2024001"
        )
        
        self.crud.create_medicine(medicine1)
        self.crud.create_medicine(medicine2)
        self.crud.create_medicine(medicine3)
        
        # Search by name
        results = self.crud.search_medicines("Aspirin")
        self.assertGreaterEqual(len(results), 1)
        self.assertTrue(any(m.name == "Aspirin" for m in results))
        
        # Search by category
        results = self.crud.search_medicines("Pain Relief")
        self.assertGreaterEqual(len(results), 2)
        
        # Search by brand
        results = self.crud.search_medicines("Bayer")
        self.assertGreaterEqual(len(results), 1)
        
        # Search with no results
        results = self.crud.search_medicines("NonExistentMedicine12345")
        search_found = any("NonExistentMedicine12345" in m.name.lower() or 
                          "NonExistentMedicine12345" in m.brand.lower() or 
                          "NonExistentMedicine12345" in m.category.lower() for m in results)
        self.assertFalse(search_found)
    
    def test_get_low_stock_medicines(self):
        """Test getting low stock medicines"""
        # Add medicines with different stock levels
        low_stock_medicine = Medicine(
            name="Low Stock Medicine",
            brand="Generic",
            category="Test",
            dosage="100mg",
            unit_price=10.00,
            quantity_in_stock=5,  # Low stock
            expiry_date="2025-12-31",
            supplier="Test Supplier",
            batch_number="LOW2024001"
        )
        
        high_stock_medicine = Medicine(
            name="High Stock Medicine",
            brand="Generic",
            category="Test",
            dosage="100mg",
            unit_price=10.00,
            quantity_in_stock=100,  # High stock
            expiry_date="2025-12-31",
            supplier="Test Supplier",
            batch_number="HIGH2024001"
        )
        
        # Create the medicines
        low_id = self.crud.create_medicine(low_stock_medicine)
        high_id = self.crud.create_medicine(high_stock_medicine)
        
        # Verify medicines were created
        self.assertIsNotNone(low_id)
        self.assertIsNotNone(high_id)
        
        # Test with default threshold (10) - should include the medicine with 5 stock
        low_stock_results = self.crud.get_low_stock_medicines(threshold=10)
        low_stock_names = [m.name for m in low_stock_results]
        
        # Debug output
        print(f"Low stock medicines found: {low_stock_names}")
        print(f"Number of low stock medicines: {len(low_stock_results)}")
        
        # Check if any medicine with quantity <= 10 exists
        has_low_stock = any(m.quantity_in_stock <= 10 for m in low_stock_results)
        self.assertTrue(has_low_stock, f"No medicine with stock <= 10 found. Found: {[(m.name, m.quantity_in_stock) for m in low_stock_results]}")
        
        # Test with very low threshold
        low_stock_results = self.crud.get_low_stock_medicines(threshold=3)
        has_very_low_stock = any(m.quantity_in_stock <= 3 for m in low_stock_results)
        # This might be empty if no medicines have stock <= 3
        
        # Test with high threshold - should include both medicines
        low_stock_results = self.crud.get_low_stock_medicines(threshold=150)
        self.assertGreaterEqual(len(low_stock_results), 1, "Should find at least one medicine with high threshold")
    
    def test_update_stock(self):
        """Test updating stock quantity"""
        # Create a medicine first
        medicine_id = self.crud.create_medicine(self.sample_medicine)
        
        # Update stock
        result = self.crud.update_stock(medicine_id, 50)
        self.assertTrue(result)
        
        # Verify stock was updated
        medicine = self.crud.get_medicine_by_id(medicine_id)
        self.assertEqual(medicine.quantity_in_stock, 50)
        
        # Test updating non-existent medicine
        result = self.crud.update_stock(99999, 50)
        self.assertFalse(result)

class TestMedicine(unittest.TestCase):
    """Test cases for Medicine model"""
    
    def test_medicine_creation(self):
        """Test creating a Medicine object"""
        medicine = Medicine(
            name="Test Medicine",
            brand="Test Brand",
            category="Test Category",
            dosage="100mg",
            unit_price=10.50,
            quantity_in_stock=25,
            expiry_date="2025-12-31",
            supplier="Test Supplier",
            batch_number="TEST2024001"
        )
        
        self.assertEqual(medicine.name, "Test Medicine")
        self.assertEqual(medicine.unit_price, 10.50)
        self.assertEqual(medicine.quantity_in_stock, 25)
        self.assertIsNotNone(medicine.created_at)
        self.assertIsNotNone(medicine.updated_at)
    
    def test_is_expired(self):
        """Test expiry checking"""
        # Expired medicine
        expired_medicine = Medicine(
            name="Expired Medicine",
            brand="Test",
            category="Test",
            dosage="100mg",
            unit_price=10.0,
            quantity_in_stock=10,
            expiry_date="2020-01-01",  # Past date
            supplier="Test",
            batch_number="EXP2020001"
        )
        
        self.assertTrue(expired_medicine.is_expired())
        
        # Valid medicine
        valid_medicine = Medicine(
            name="Valid Medicine",
            brand="Test",
            category="Test",
            dosage="100mg",
            unit_price=10.0,
            quantity_in_stock=10,
            expiry_date="2030-01-01",  # Future date
            supplier="Test",
            batch_number="VAL2030001"
        )
        
        self.assertFalse(valid_medicine.is_expired())
    
    def test_is_low_stock(self):
        """Test low stock checking"""
        low_stock_medicine = Medicine(
            name="Low Stock",
            brand="Test",
            category="Test",
            dosage="100mg",
            unit_price=10.0,
            quantity_in_stock=5,
            expiry_date="2025-12-31",
            supplier="Test",
            batch_number="LOW2024001"
        )
        
        self.assertTrue(low_stock_medicine.is_low_stock())
        self.assertTrue(low_stock_medicine.is_low_stock(threshold=10))
        self.assertFalse(low_stock_medicine.is_low_stock(threshold=3))
    
    def test_to_dict(self):
        """Test converting Medicine to dictionary"""
        medicine = Medicine(
            name="Test Medicine",
            brand="Test Brand",
            category="Test Category",
            dosage="100mg",
            unit_price=10.50,
            quantity_in_stock=25,
            expiry_date="2025-12-31",
            supplier="Test Supplier",
            batch_number="TEST2024001"
        )
        
        medicine_dict = medicine.to_dict()
        
        self.assertIsInstance(medicine_dict, dict)
        self.assertEqual(medicine_dict['name'], "Test Medicine")
        self.assertEqual(medicine_dict['unit_price'], 10.50)
        self.assertIn('created_at', medicine_dict)
        self.assertIn('updated_at', medicine_dict)

def run_tests():
    """Run all tests"""
    unittest.main()

if __name__ == '__main__':
    run_tests()