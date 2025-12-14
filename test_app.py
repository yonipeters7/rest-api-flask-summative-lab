import pytest
import json
from unittest.mock import Mock, patch
from app import app, inventory

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

@pytest.fixture
def reset_inventory():
    from app import inventory
    original = inventory.copy()
    inventory.clear()
    inventory.extend([
        {"id": 1, "product_name": "Test Product", "brands": "Test", "ingredients_text": "test", "barcode": "123", "price": 9.99, "stock": 10}
    ])
    yield
    inventory.clear()
    inventory.extend(original)

# test GET all
def test_get_all(client, reset_inventory):
    response = client.get('/inventory')
    data = json.loads(response.data)
    assert response.status_code == 200
    assert len(data['data']) == 1

# test GET single
def test_get_single(client, reset_inventory):
    response = client.get('/inventory/1')
    data = json.loads(response.data)
    assert response.status_code == 200
    assert data['data']['product_name'] == 'Test Product'

# test GET not found
def test_get_not_found(client, reset_inventory):
    response = client.get('/inventory/999')
    assert response.status_code == 404

# test POST
def test_add_item(client, reset_inventory):
    new_item = {"product_name": "New Product", "price": 5.99, "stock": 20}
    response = client.post('/inventory', data=json.dumps(new_item), content_type='application/json')
    data = json.loads(response.data)
    assert response.status_code == 201
    assert data['data']['product_name'] == 'New Product'

# test POST missing field
def test_add_missing_field(client, reset_inventory):
    item = {"product_name": "Test"}
    response = client.post('/inventory', data=json.dumps(item), content_type='application/json')
    assert response.status_code == 400

# test PATCH
def test_update(client, reset_inventory):
    update = {"price": 12.99}
    response = client.patch('/inventory/1', data=json.dumps(update), content_type='application/json')
    data = json.loads(response.data)
    assert response.status_code == 200
    assert data['data']['price'] == 12.99

# test DELETE
def test_delete(client, reset_inventory):
    response = client.delete('/inventory/1')
    assert response.status_code == 200

# test openfoodfacts barcode
@patch('app.requests.get')
def test_search_barcode(mock_get, client):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "status": 1,
        "product": {"product_name": "Coca-Cola", "brands": "Coca-Cola", "ingredients_text": "water"}
    }
    mock_get.return_value = mock_response
    response = client.get('/api/product/123456')
    data = json.loads(response.data)
    assert response.status_code == 200
    assert data['data']['product_name'] == 'Coca-Cola'

# test openfoodfacts search
@patch('app.requests.get')
def test_search_name(mock_get, client):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "products": [{"code": "123", "product_name": "Test", "brands": "Test"}]
    }
    mock_get.return_value = mock_response
    response = client.get('/api/product/search/test')
    data = json.loads(response.data)
    assert response.status_code == 200
    assert len(data['data']) == 1
