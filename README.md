# Inventory Management System

Flask REST API for managing inventory with OpenFoodFacts integration.

## Setup

```bash
pip3 install -r requirements.txt
```

## Running

Start Flask server:
```bash
python3 app.py
```

Start CLI (in new terminal):
```bash
python3 cli.py
```

## API Endpoints

- `GET /inventory` - Get all items
- `GET /inventory/<id>` - Get one item
- `POST /inventory` - Add item
- `PATCH /inventory/<id>` - Update item
- `DELETE /inventory/<id>` - Delete item
- `GET /api/product/<barcode>` - Get product from OpenFoodFacts
- `GET /api/product/search/<name>` - Search OpenFoodFacts

## Examples

Get all:
```bash
curl http://127.0.0.1:5000/inventory
```

Add item:
```bash
curl -X POST http://127.0.0.1:5000/inventory -H "Content-Type: application/json" -d '{"product_name": "Milk", "price": 3.99, "stock": 50}'
```

Update:
```bash
curl -X PATCH http://127.0.0.1:5000/inventory/1 -H "Content-Type: application/json" -d '{"price": 4.99}'
```

## Testing

```bash
pytest test_app.py -v
```

## CLI Menu

1. View All
2. View Item
3. Add Item
4. Update Item
5. Delete Item
6. Search by Barcode
7. Search by Name
8. Exit
