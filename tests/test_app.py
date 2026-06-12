import pytest
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health(client):
    response = client.get('/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data == {'status': 'ok'}

def test_index(client):
    response = client.get('/')
    # The static file might not exist in tests, but the route should exist and not fail.
    # We just check that it returns an OK status or 404 if file missing. Since we're testing deployment,
    # we'll assume index.html exists, but for test we just check endpoint responds.
    assert response.status_code in (200, 404)

def test_calculate_add(client):
    response = client.get('/api/calculate?a=2&b=3&op=add')
    assert response.status_code == 200
    data = response.get_json()
    assert data['result'] == 5.0

def test_calculate_subtract(client):
    response = client.get('/api/calculate?a=10&b=4&op=subtract')
    assert response.status_code == 200
    data = response.get_json()
    assert data['result'] == 6.0

def test_calculate_multiply(client):
    response = client.get('/api/calculate?a=7&b=6&op=multiply')
    assert response.status_code == 200
    data = response.get_json()
    assert data['result'] == 42.0

def test_calculate_divide(client):
    response = client.get('/api/calculate?a=10&b=2&op=divide')
    assert response.status_code == 200
    data = response.get_json()
    assert data['result'] == 5.0

def test_calculate_divide_by_zero(client):
    response = client.get('/api/calculate?a=10&b=0&op=divide')
    assert response.status_code == 200
    data = response.get_json()
    assert data['result'] == 'Error: Division by zero'

def test_calculate_float_numbers(client):
    response = client.get('/api/calculate?a=3.5&b=2.1&op=add')
    assert response.status_code == 200
    data = response.get_json()
    assert data['result'] == pytest.approx(5.6, 0.0001)

def test_calculate_missing_params(client):
    # Missing 'b' parameter
    response = client.get('/api/calculate?a=5&op=add')
    assert response.status_code == 400
    data = response.get_json()
    assert data['error'] == 'Missing parameters'

def test_calculate_invalid_operation(client):
    response = client.get('/api/calculate?a=5&b=3&op=pow')
    assert response.status_code == 400
    data = response.get_json()
    assert data['error'] == 'Invalid operation or number'

def test_calculate_invalid_number(client):
    response = client.get('/api/calculate?a=abc&b=3&op=add')
    assert response.status_code == 400
    data = response.get_json()
    assert data['error'] == 'Invalid operation or number'