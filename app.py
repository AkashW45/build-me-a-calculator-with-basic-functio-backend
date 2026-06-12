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
            <input type="text" class="display" id="display" value="0" readonly>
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
  display.value = '0';
}

function deleteDigit() {
  currentInput = currentInput.slice(0, -1);
  display.value = currentInput || '0';
}
</script>
</body>
</html>
''')

@app.route('/health')
def health():
    return jsonify({'status': 'ok'})

import re

def tokenize(expr):
    """Split expression into tokens (numbers, operators, parentheses)."""
    token_pattern = r'(\d+\.?\d*|[-+*/()]|\.)'
    tokens = re.findall(token_pattern, expr.replace(' ', ''))
    return tokens

class Parser:
    """Recursive descent parser for BODMAS."""
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, expected=None):
        tok = self.tokens[self.pos]
        if expected and tok != expected:
            raise ValueError(f"Expected {expected}, got {tok}")
        self.pos += 1
        return tok

    def parse_expression(self):
        # Expression: Term ( (+|-) Term )*
        result = self.parse_term()
        while self.peek() in ('+', '-'):
            op = self.consume()
            right = self.parse_term()
            if op == '+':
                result = result + right
            else:
                result = result - right
        return result

    def parse_term(self):
        # Term: Factor ( (*|/) Factor )*
        result = self.parse_factor()
        while self.peek() in ('*', '/'):
            op = self.consume()
            right = self.parse_factor()
            if op == '*':
                result = result * right
            else:
                if right == 0:
                    raise ValueError('Division by zero')
                result = result / right
        return result

    def parse_factor(self):
        # Factor: Number | '(' Expression ')' | ('+'|'-') Factor (for unary minus)
        tok = self.peek()
        if tok == '(':
            self.consume('(')
            result = self.parse_expression()
            self.consume(')')
            return result
        elif tok in ('+', '-'):
            op = self.consume()
            factor = self.parse_factor()
            return factor if op == '+' else -factor
        else:
            # Number
            if tok is None:
                raise ValueError('Unexpected end of expression')
            try:
                value = float(tok)
            except ValueError:
                raise ValueError(f'Invalid token: {tok}')
            self.consume()
            return value

def evaluate_expression(expr_str):
    """Evaluate an expression string with BODMAS precedence."""
    if not expr_str or not isinstance(expr_str, str):
        raise ValueError('Invalid expression')
    tokens = tokenize(expr_str)
    if not tokens:
        raise ValueError('Empty expression')
    parser = Parser(tokens)
    result = parser.parse_expression()
    # Ensure all tokens consumed
    if parser.pos != len(tokens):
        raise ValueError('Unexpected token after expression')
    return result

# Keep the old calculate function for backward compatibility (optional)
def calculate(a, b, op):
    """Binary operation (kept for backward compatibility, not used by new endpoint)."""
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
    # New single-parameter interface
    expression = request.args.get('expression')
    if not expression:
        return jsonify({'error': 'Missing expression parameter'}), 400
    try:
        result = evaluate_expression(expression)
        return jsonify({'result': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)