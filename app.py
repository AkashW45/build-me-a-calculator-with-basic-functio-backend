from flask import Flask, request, jsonify, send_from_directory, render_template_string

app = Flask(__name__, static_folder='static', static_url_path='')

@app.route('/')
def index():
    return render_template_string('''
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Calculator</title>
<style>
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }
  body {
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  }
  .calculator {
    background: #2c3e50;
    border-radius: 16px;
    padding: 24px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    width: 320px;
  }
  .display {
    background: #ecf0f1;
    color: #2c3e50;
    font-size: 2.5rem;
    text-align: right;
    padding: 12px 16px;
    border-radius: 8px;
    margin-bottom: 20px;
    min-height: 60px;
    font-weight: bold;
    overflow-x: auto;
  }
  .buttons {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
  }
  .btn {
    border: none;
    border-radius: 8px;
    padding: 16px;
    font-size: 1.5rem;
    font-weight: bold;
    cursor: pointer;
    transition: transform 0.1s, box-shadow 0.1s;
    color: white;
  }
  .btn:active {
    transform: scale(0.95);
    box-shadow: 0 2px 5px rgba(0,0,0,0.2);
  }
  .btn-number {
    background: #3498db;
  }
  .btn-operator {
    background: #e67e22;
  }
  .btn-function {
    background: #95a5a6;
  }
  .btn-equals {
    background: #27ae60;
  }
  .btn-clear {
    background: #e74c3c;
  }
  .span-two {
    grid-column: span 2;
  }
</style>
</head>
<body>
<div class="calculator">
  <div class="display" id="display">0</div>
  <div class="buttons">
    <button class="btn btn-function btn-clear span-two" onclick="clearDisplay()">AC</button>
    <button class="btn btn-function" onclick="deleteDigit()">⌫</button>
    <button class="btn btn-operator" onclick="appendOperator('/')">÷</button>
    <button class="btn btn-number" onclick="appendDigit('7')">7</button>
    <button class="btn btn-number" onclick="appendDigit('8')">8</button>
    <button class="btn btn-number" onclick="appendDigit('9')">9</button>
    <button class="btn btn-operator" onclick="appendOperator('*')">×</button>
    <button class="btn btn-number" onclick="appendDigit('4')">4</button>
    <button class="btn btn-number" onclick="appendDigit('5')">5</button>
    <button class="btn btn-number" onclick="appendDigit('6')">6</button>
    <button class="btn btn-operator" onclick="appendOperator('-')">−</button>
    <button class="btn btn-number" onclick="appendDigit('1')">1</button>
    <button class="btn btn-number" onclick="appendDigit('2')">2</button>
    <button class="btn btn-number" onclick="appendDigit('3')">3</button>
    <button class="btn btn-operator" onclick="appendOperator('+')">+</button>
    <button class="btn btn-number span-two" onclick="appendDigit('0')">0</button>
    <button class="btn btn-number" onclick="appendDigit('.')">.</button>
    <button class="btn btn-equals" onclick="calculateResult()">=</button>
  </div>
</div>
<script>
let display = document.getElementById('display');
let currentInput = '';
let operator = '';
let firstOperand = null;

function appendDigit(digit) {
  if (digit === '.' && currentInput.includes('.')) return;
  currentInput += digit;
  display.innerText = currentInput;
}

function appendOperator(op) {
  if (currentInput === '' && firstOperand === null) return;
  if (firstOperand === null) {
    firstOperand = parseFloat(currentInput);
    operator = op;
    currentInput = '';
  } else {
    calculateIntermediate();
    operator = op;
  }
}

function calculateIntermediate() {
  if (firstOperand !== null && operator !== '' && currentInput !== '') {
    const secondOperand = parseFloat(currentInput);
    const opMap = {'+': 'add', '-': 'subtract', '*': 'multiply', '/': 'divide'};
    const opParam = opMap[operator];
    if (!opParam) return;
    const url = `/api/calculate?a=${firstOperand}&b=${secondOperand}&op=${opParam}`;
    fetch(url)
      .then(res => res.json())
      .then(data => {
        if (data.error) {
          display.innerText = data.error;
        } else {
          display.innerText = data.result;
          firstOperand = data.result;
        }
      })
      .catch(() => display.innerText = 'Error');
    currentInput = '';
    operator = '';
  }
}

function calculateResult() {
  if (firstOperand !== null && operator !== '' && currentInput !== '') {
    calculateIntermediate();
  }
}

function clearDisplay() {
  currentInput = '';
  firstOperand = null;
  operator = '';
  display.innerText = '0';
}

function deleteDigit() {
  currentInput = currentInput.slice(0, -1);
  display.innerText = currentInput || '0';
}
</script>
</body>
</html>
''')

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