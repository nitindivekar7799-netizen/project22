from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

# Initialize Flask app
app = Flask(__name__)




# Database configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'inventory.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False



# Initialize database
db = SQLAlchemy(app)

# Product Model
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500), nullable=True)
    price = db.Column(db.Float, nullable=False)
    total_quantity = db.Column(db.Integer, nullable=False)
    available_quantity = db.Column(db.Integer, nullable=False)
    need_restock = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Product {self.name}>'
    
    # Method to calculate if restock is needed
    def calculate_restock_status(self):
        if self.total_quantity > 0:
            # If available quantity is less than 20% of total quantity
            self.need_restock = self.available_quantity < (0.2 * self.total_quantity)
        else:
            self.need_restock = False
        return self.need_restock
    
    # Convert product object to dictionary
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'price': self.price,
            'total_quantity': self.total_quantity,
            'available_quantity': self.available_quantity,
            'need_restock': self.need_restock,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

# Create tables
with app.app_context():
    db.create_all()

# POST /product - Add a new product
@app.route('/product', methods=['POST'])
def add_product():
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'price', 'total_quantity', 'available_quantity']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Create new product
        new_product = Product(
            name=data['name'],
            description=data.get('description', ''),
            price=float(data['price']),
            total_quantity=int(data['total_quantity']),
            available_quantity=int(data['available_quantity'])
        )
        
        # Calculate restock status
        new_product.calculate_restock_status()
        
        # Add to database
        db.session.add(new_product)
        db.session.commit()
        
        return jsonify({
            'message': 'Product added successfully',
            'product': new_product.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# GET /product - Retrieve all products
@app.route('/product', methods=['GET'])
def get_all_products():
    try:
        products = Product.query.all()
        return jsonify({
            'products': [product.to_dict() for product in products],
            'count': len(products)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# GET /product/<id> - Get details of a specific product
@app.route('/product/<int:product_id>', methods=['GET'])
def get_product(product_id):
    try:
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'error': 'Product not found'}), 404
        
        return jsonify({'product': product.to_dict()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# PUT /product/<id> - Update product details
@app.route('/product/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    try:
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'error': 'Product not found'}), 404
        
        data = request.get_json()
        
        # Update fields if provided
        if 'name' in data:
            product.name = data['name']
        if 'description' in data:
            product.description = data['description']
        if 'price' in data:
            product.price = float(data['price'])
        if 'total_quantity' in data:
            product.total_quantity = int(data['total_quantity'])
        if 'available_quantity' in data:
            product.available_quantity = int(data['available_quantity'])
        
        # Recalculate restock status
        product.calculate_restock_status()
        product.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Product updated successfully',
            'product': product.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# DELETE /product/<id> - Delete a product
@app.route('/product/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    try:
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'error': 'Product not found'}), 404
        
        db.session.delete(product)
        db.session.commit()
        
        return jsonify({'message': 'Product deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# GET /restock/<id> - Check if specific product needs restocking
@app.route('/restock/<int:product_id>', methods=['GET'])
def check_restock(product_id):
    try:
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'error': 'Product not found'}), 404
        
        # Recalculate restock status to ensure it's up to date
        needs_restock = product.calculate_restock_status()
        db.session.commit()
        
        return jsonify({
            'product_id': product.id,
            'name': product.name,
            'available_quantity': product.available_quantity,
            'total_quantity': product.total_quantity,
            'need_restock': needs_restock,
            'threshold': 0.2 * product.total_quantity if product.total_quantity > 0 else 0
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# PUT /restock/update/<id> - Manually update restock status
@app.route('/restock/update/<int:product_id>', methods=['PUT'])
def update_restock_status(product_id):
    try:
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'error': 'Product not found'}), 404
        
        data = request.get_json()
        
        if 'need_restock' in data:
            product.need_restock = bool(data['need_restock'])
            product.updated_at = datetime.utcnow()
            db.session.commit()
            
            return jsonify({
                'message': 'Restock status updated successfully',
                'product': product.to_dict()
            }), 200
        else:
            return jsonify({'error': 'Missing need_restock field'}), 400
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# GET /restock/list - List products that need restocking
@app.route('/restock/list', methods=['GET'])
def list_restock_products():
    try:
        # Get products where need_restock is True
        products = Product.query.filter_by(need_restock=True).all()
        
        return jsonify({
            'products': [product.to_dict() for product in products],
            'count': len(products)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Health check endpoint
@app.route('/', methods=['GET'])
def health_check():
    return jsonify({'message': 'Stock Management System API is running!'}), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)