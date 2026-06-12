import pytest
import json
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_index_get_returns_200(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'<!DOCTYPE html>' in response.data
    assert b'Calculator' in response.data

def test_health_returns_ok(client):
    response = client.get('/health')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data == {'status': 'ok'}

def test_calculate_add_success(client):
    response = client.get('/api/calculate?a=10&b=5&op=add')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data == {'result': 15.0}

def test_calculate_subtract_success(client):
    response = client.get('/api/calculate?a=20&b=8&op=subtract')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data == {'result': 12.0}

def test_calculate_divide_by_zero_returns_error_message(client):
    response = client.get('/api/calculate?a=10&b=0&op=divide')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data == {'result': 'Error: Division by zero'}

def test_calculate_missing_parameters_returns_400(client):
    response = client.get('/api/calculate?a=5')
    assert response.status_code == 400
    data = json.loads(response.data)
    assert 'error' in data

def test_calculate_invalid_operation_returns_400(client):
    response = client.get('/api/calculate?a=5&b=2&op=mod')
    assert response.status_code == 400
    data = json.loads(response.data)
    assert data == {'error': 'Invalid operation or number'}

def test_calculate_invalid_number_returns_400(client):
    response = client.get('/api/calculate?a=abc&b=2&op=add')
    assert response.status_code == 400
    data = json.loads(response.data)
    assert data == {'error': 'Invalid operation or number'}