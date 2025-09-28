#!/usr/bin/env python3
"""
Medicine Inventory Management System - Web Interface
Flask web application with beautiful UI
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from datetime import datetime
from crud import MedicineCRUD
from models import Medicine
from utils import InventoryUtils
import os

app = Flask(__name__)
app.secret_key = 'medicine_inventory_secret_key_2024'  # Change this in production

# Initialize CRUD operations
crud = MedicineCRUD()
utils = InventoryUtils()

@app.route('/')
def dashboard():
    """Main dashboard page"""
    medicines = crud.get_all_medicines()
    report = utils.generate_inventory_report(medicines)
    
    # Get medicines with warnings
    low_stock_medicines = crud.get_low_stock_medicines(threshold=10)
    expiring_soon = utils.get_medicines_expiring_soon(medicines, days=30)
    expired_medicines = [m for m in medicines if m.is_expired()]
    
    return render_template('dashboard.html', 
                         report=report,
                         low_stock_count=len(low_stock_medicines),
                         expiring_soon_count=len(expiring_soon),
                         expired_count=len(expired_medicines))

@app.route('/medicines')
def medicines_list():
    """List all medicines"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)
    
    if search:
        medicines = crud.search_medicines(search)
    else:
        medicines = crud.get_all_medicines()
    
    # Add status information to each medicine
    for medicine in medicines:
        medicine.expiry_status = utils.get_expiry_status(medicine.expiry_date)
        medicine.stock_status = utils.get_stock_status(medicine.quantity_in_stock)
    
    return render_template('medicines_list.html', 
                         medicines=medicines, 
                         search=search)

@app.route('/medicine/add', methods=['GET', 'POST'])
def add_medicine():
    """Add new medicine"""
    if request.method == 'POST':
        try:
            medicine_data = {
                'name': request.form.get('name', '').strip(),
                'brand': request.form.get('brand', '').strip(),
                'category': request.form.get('category', '').strip(),
                'dosage': request.form.get('dosage', '').strip(),
                'unit_price': float(request.form.get('unit_price', 0)),
                'quantity_in_stock': int(request.form.get('quantity_in_stock', 0)),
                'expiry_date': request.form.get('expiry_date', '').strip(),
                'supplier': request.form.get('supplier', '').strip(),
                'batch_number': request.form.get('batch_number', '').strip()
            }
            
            # Validate data
            errors = utils.validate_medicine_data(medicine_data)
            if errors:
                for error in errors:
                    flash(error, 'error')
                return render_template('medicine_form.html', 
                                     form_data=medicine_data, 
                                     action='Add')
            
            # Create medicine
            medicine = Medicine(**medicine_data)
            medicine_id = crud.create_medicine(medicine)
            
            if medicine_id:
                flash('Medicine added successfully!', 'success')
                return redirect(url_for('medicines_list'))
            else:
                flash('Failed to add medicine. Please try again.', 'error')
                
        except ValueError as e:
            flash(f'Invalid input: {str(e)}', 'error')
        except Exception as e:
            flash(f'Error: {str(e)}', 'error')
    
    return render_template('medicine_form.html', 
                         form_data={}, 
                         action='Add')

@app.route('/medicine/edit/<int:medicine_id>', methods=['GET', 'POST'])
def edit_medicine(medicine_id):
    """Edit existing medicine"""
    medicine = crud.get_medicine_by_id(medicine_id)
    if not medicine:
        flash('Medicine not found!', 'error')
        return redirect(url_for('medicines_list'))
    
    if request.method == 'POST':
        try:
            medicine_data = {
                'name': request.form.get('name', '').strip(),
                'brand': request.form.get('brand', '').strip(),
                'category': request.form.get('category', '').strip(),
                'dosage': request.form.get('dosage', '').strip(),
                'unit_price': float(request.form.get('unit_price', 0)),
                'quantity_in_stock': int(request.form.get('quantity_in_stock', 0)),
                'expiry_date': request.form.get('expiry_date', '').strip(),
                'supplier': request.form.get('supplier', '').strip(),
                'batch_number': request.form.get('batch_number', '').strip()
            }
            
            # Validate data
            errors = utils.validate_medicine_data(medicine_data)
            if errors:
                for error in errors:
                    flash(error, 'error')
                return render_template('medicine_form.html', 
                                     form_data=medicine_data, 
                                     action='Edit',
                                     medicine_id=medicine_id)
            
            # Update medicine
            updated_medicine = Medicine(**medicine_data)
            if crud.update_medicine(medicine_id, updated_medicine):
                flash('Medicine updated successfully!', 'success')
                return redirect(url_for('medicines_list'))
            else:
                flash('Failed to update medicine. Please try again.', 'error')
                
        except ValueError as e:
            flash(f'Invalid input: {str(e)}', 'error')
        except Exception as e:
            flash(f'Error: {str(e)}', 'error')
    
    # Convert medicine to dict for form
    form_data = medicine.to_dict()
    return render_template('medicine_form.html', 
                         form_data=form_data, 
                         action='Edit',
                         medicine_id=medicine_id)

@app.route('/medicine/delete/<int:medicine_id>', methods=['POST'])
def delete_medicine(medicine_id):
    """Delete medicine"""
    medicine = crud.get_medicine_by_id(medicine_id)
    if not medicine:
        flash('Medicine not found!', 'error')
    else:
        if crud.delete_medicine(medicine_id):
            flash(f'Medicine "{medicine.name}" deleted successfully!', 'success')
        else:
            flash('Failed to delete medicine. Please try again.', 'error')
    
    return redirect(url_for('medicines_list'))

@app.route('/medicine/stock/<int:medicine_id>', methods=['POST'])
def update_stock(medicine_id):
    """Update medicine stock via AJAX"""
    try:
        new_quantity = int(request.form.get('quantity', 0))
        if new_quantity < 0:
            return jsonify({'success': False, 'message': 'Quantity must be non-negative'})
        
        if crud.update_stock(medicine_id, new_quantity):
            medicine = crud.get_medicine_by_id(medicine_id)
            stock_status = utils.get_stock_status(new_quantity)
            return jsonify({
                'success': True, 
                'message': 'Stock updated successfully!',
                'new_quantity': new_quantity,
                'stock_status': stock_status
            })
        else:
            return jsonify({'success': False, 'message': 'Failed to update stock'})
            
    except ValueError:
        return jsonify({'success': False, 'message': 'Invalid quantity'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/reports')
def reports():
    """Reports page"""
    medicines = crud.get_all_medicines()
    report = utils.generate_inventory_report(medicines)
    
    # Get detailed lists for reports
    low_stock_medicines = crud.get_low_stock_medicines(threshold=10)
    expiring_soon = utils.get_medicines_expiring_soon(medicines, days=30)
    expired_medicines = [m for m in medicines if m.is_expired()]
    
    # Add status to medicines
    for medicine_list in [low_stock_medicines, expiring_soon, expired_medicines]:
        for medicine in medicine_list:
            medicine.expiry_status = utils.get_expiry_status(medicine.expiry_date)
            medicine.stock_status = utils.get_stock_status(medicine.quantity_in_stock)
    
    return render_template('reports.html',
                         report=report,
                         low_stock_medicines=low_stock_medicines,
                         expiring_soon=expiring_soon,
                         expired_medicines=expired_medicines)

@app.route('/api/dashboard-data')
def dashboard_data():
    """API endpoint for dashboard data"""
    medicines = crud.get_all_medicines()
    report = utils.generate_inventory_report(medicines)
    
    # Prepare data for charts
    category_data = [{'name': cat, 'value': count} for cat, count in report['categories'].items()]
    
    stock_status_data = [
        {'name': 'In Stock', 'value': len([m for m in medicines if utils.get_stock_status(m.quantity_in_stock) == 'IN_STOCK'])},
        {'name': 'Low Stock', 'value': len([m for m in medicines if utils.get_stock_status(m.quantity_in_stock) == 'LOW_STOCK'])},
        {'name': 'Out of Stock', 'value': len([m for m in medicines if utils.get_stock_status(m.quantity_in_stock) == 'OUT_OF_STOCK'])}
    ]
    
    return jsonify({
        'categories': category_data,
        'stock_status': stock_status_data,
        'total_value': report['total_value']
    })

@app.template_filter('currency')
def currency_filter(amount):
    """Template filter for currency formatting"""
    return utils.format_currency(float(amount))

@app.template_filter('date_format')
def date_format_filter(date_string):
    """Template filter for date formatting"""
    return utils.format_date(date_string)

if __name__ == '__main__':
    # Create templates and static directories if they don't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    
    app.run(debug=True, host='0.0.0.0', port=5000)