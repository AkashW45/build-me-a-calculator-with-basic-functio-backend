from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_folder='static', static_url_path='')

@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/health')
def health():
    return jsonify({'status': 'ok'})

def calculate(a, b, op):
    try:
        a = float(a)
        b = float(b)
        if op == 'add':
            return a + b
        elif op == 'subtract':
            return a - b
        elif op == 'multiply':
            return a * b
        elif op == 'divide':
            if b == 0:
                return 'Error: Division by zero'
            return a / b
        else:
            return None
    except ValueError:
        return None

@app.route('/api/calculate', methods=['GET'])
def api_calculate():
    a = request.args.get('a')
    b = request.args.get('b')
    op = request.args.get('op')
    if not all([a, b, op]):
        return jsonify({'error': 'Missing parameters'}), 400
    result = calculate(a, b, op)
    if result is None:
        return jsonify({'error': 'Invalid operation or number'}), 400
    return jsonify({'result': result})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)