import pytest
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_calculate_simple_expression(client):
    resp = client.get('/api/calculate?expression=8+5-3')
    assert resp.status_code == 200
    data = resp.get_json()
    assert data['result'] == 10

@pytest.mark.parametrize("expression, expected", [
    ("5+5/5*5", 10.0),
    ("(2+3)*4", 20.0)
])
def test_calculate_complex_expression(client, expression, expected):
    resp = client.get(f'/api/calculate?expression={expression}')
    assert resp.status_code == 200
    data = resp.get_json()
    assert data['result'] == expected

def test_calculate_unary_minus(client):
    resp = client.get('/api/calculate?expression=-5+3')
    assert resp.status_code == 200
    data = resp.get_json()
    assert data['result'] == -2

def test_calculate_division_by_zero(client):
    resp = client.get('/api/calculate?expression=10/0')
    assert resp.status_code == 400
    data = resp.get_json()
    assert 'error' in data
    assert 'Division by zero' in data['error']

def test_calculate_missing_expression(client):
    resp = client.get('/api/calculate')
    assert resp.status_code == 400
    data = resp.get_json()
    assert data['error'] == 'Missing expression parameter'

def test_calculate_invalid_token(client):
    resp = client.get('/api/calculate?expression=5+abc')
    assert resp.status_code == 400
    data = resp.get_json()
    assert 'Invalid token' in data['error']