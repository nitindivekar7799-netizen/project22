# Deployment Instructions

## Uploading to GitHub

To upload this project to GitHub, follow these steps:

1. Create a new repository on GitHub (without initializing with README)
2. Connect your local repository to the remote repository:
   ```bash
   git remote add origin https://github.com/yourusername/your-repo-name.git
   ```
3. Push the code to GitHub:
   ```bash
   git push -u origin master
   ```

## Running the Application

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the Flask application:
   ```bash
   python app.py
   ```

3. Access the API at `http://localhost:5000`

## API Endpoints Summary

### Product Management
- `POST /product` - Add a new product
- `GET /product` - Retrieve all products
- `GET /product/<id>` - Get details of a specific product
- `PUT /product/<id>` - Update product details
- `DELETE /product/<id>` - Delete a product

### Restock Management
- `GET /restock/<id>` - Check if a specific product needs restocking
- `PUT /restock/update/<id>` - Manually update restock status
- `GET /restock/list` - List all products that need restocking

## Testing the API

You can test the API using tools like:
- PowerShell's `Invoke-WebRequest`
- Postman
- curl (on Unix systems)

Example PowerShell commands:
```powershell
# Add a product
Invoke-WebRequest -Uri http://localhost:5000/product -Method POST -Body '{"name": "Product Name", "price": 100.0, "total_quantity": 50, "available_quantity": 30}' -ContentType "application/json"

# Get all products
Invoke-WebRequest -Uri http://localhost:5000/product -Method GET

# Check if product needs restocking
Invoke-WebRequest -Uri http://localhost:5000/restock/1 -Method GET
```

## Database

The application uses SQLite for data storage. The database file (`inventory.db`) will be created automatically when you run the application for the first time.