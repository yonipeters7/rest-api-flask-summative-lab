from flask import Flask, jsonify, request
import requests

app = Flask(__name__)

# mock database
inventory = [
    {
        "id": 1,
        "product_name": "Organic Almond Milk",
        "brands": "Silk",
        "ingredients_text": "Filtered water, almonds, cane sugar",
        "barcode": "025293600577",
        "price": 4.99,
        "stock": 50
    },
    {
        "id": 2,
        "product_name": "Whole Wheat Bread",
        "brands": "Dave's Killer Bread",
        "ingredients_text": "Whole wheat flour, water",
        "barcode": "013784012345",
        "price": 5.49,
        "stock": 30
    },
    {
        "id": 3,
        "product_name": "Greek Yogurt",
        "brands": "Chobani",
        "ingredients_text": "Milk",
        "barcode": "894700010014",
        "price": 1.49,
        "stock": 100
    }
]

next_id = 4


# get all inventory
@app.route('/inventory', methods=['GET'])
def get_all_inventory():
    return jsonify({"status": "success", "data": inventory, "count": len(inventory)}), 200

# get single item
@app.route('/inventory/<int:item_id>', methods=['GET'])
def get_inventory_item(item_id):
    item = None
    for i in inventory:
        if i['id'] == item_id:
            item = i
            break

    if item:
        return jsonify({"status": "success", "data": item}), 200
    else:
        return jsonify({"status": "error", "message": "Item not found"}), 404


# add new item
@app.route('/inventory', methods=['POST'])
def add_inventory_item():
    global next_id

    data = request.get_json()

    if not data:
        return jsonify({"status": "error", "message": "No data provided"}), 400

    # check required fields
    if 'product_name' not in data or 'price' not in data or 'stock' not in data:
        return jsonify({"status": "error", "message": "Missing required field"}), 400

    new_item = {
        "id": next_id,
        "product_name": data['product_name'],
        "brands": data.get('brands', ''),
        "ingredients_text": data.get('ingredients_text', ''),
        "barcode": data.get('barcode', ''),
        "price": data['price'],
        "stock": data['stock']
    }

    inventory.append(new_item)
    next_id += 1

    return jsonify({"status": "success", "message": "Item added successfully", "data": new_item}), 201


@app.route('/inventory/<int:item_id>', methods=['PATCH'])
def update_inventory_item(item_id):
    item = next((item for item in inventory if item['id'] == item_id), None)

    if not item:
        return jsonify({"status": "error", "message": "Item not found"}), 404

    data = request.get_json()

    if not data:
        return jsonify({"status": "error", "message": "No data provided"}), 400

    updatable_fields = ['product_name', 'brands', 'ingredients_text', 'barcode', 'price', 'stock']

    for field in updatable_fields:
        if field in data:
            item[field] = data[field]

    return jsonify({"status": "success", "message": "Item updated successfully", "data": item}), 200


@app.route('/inventory/<int:item_id>', methods=['DELETE'])
def delete_inventory_item(item_id):
    global inventory

    item = next((item for item in inventory if item['id'] == item_id), None)

    if not item:
        return jsonify({"status": "error", "message": "Item not found"}), 404

    inventory = [item for item in inventory if item['id'] != item_id]

    return jsonify({"status": "success", "message": "Item deleted successfully"}), 200


@app.route('/api/product/<barcode>', methods=['GET'])
def fetch_product_by_barcode(barcode):
    try:
        url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            data = response.json()

            if data.get('status') == 1:
                product = data.get('product', {})

                product_info = {
                    "barcode": barcode,
                    "product_name": product.get('product_name', 'N/A'),
                    "brands": product.get('brands', 'N/A'),
                    "ingredients_text": product.get('ingredients_text', 'N/A'),
                    "categories": product.get('categories', 'N/A'),
                    "image_url": product.get('image_url', 'N/A')
                }

                return jsonify({"status": "success", "data": product_info}), 200
            else:
                return jsonify({"status": "error", "message": "Product not found in OpenFoodFacts database"}), 404
        else:
            return jsonify({"status": "error", "message": "Failed to fetch data from OpenFoodFacts API"}), 500

    except requests.exceptions.Timeout:
        return jsonify({"status": "error", "message": "Request timed out"}), 504
    except requests.exceptions.RequestException as e:
        return jsonify({"status": "error", "message": f"API request failed: {str(e)}"}), 500


@app.route('/api/product/search/<product_name>', methods=['GET'])
def search_product_by_name(product_name):
    try:
        url = f"https://world.openfoodfacts.org/cgi/search.pl?search_terms={product_name}&json=1"
        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            data = response.json()
            products = data.get('products', [])

            if products:
                results = []
                for product in products[:5]:
                    product_info = {
                        "barcode": product.get('code', 'N/A'),
                        "product_name": product.get('product_name', 'N/A'),
                        "brands": product.get('brands', 'N/A'),
                        "ingredients_text": product.get('ingredients_text', 'N/A'),
                        "categories": product.get('categories', 'N/A'),
                        "image_url": product.get('image_url', 'N/A')
                    }
                    results.append(product_info)

                return jsonify({"status": "success", "data": results, "count": len(results)}), 200
            else:
                return jsonify({"status": "error", "message": "No products found"}), 404
        else:
            return jsonify({"status": "error", "message": "Failed to fetch data from OpenFoodFacts API"}), 500

    except requests.exceptions.Timeout:
        return jsonify({"status": "error", "message": "Request timed out"}), 504
    except requests.exceptions.RequestException as e:
        return jsonify({"status": "error", "message": f"API request failed: {str(e)}"}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)
