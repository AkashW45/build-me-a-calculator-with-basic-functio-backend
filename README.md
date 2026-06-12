# Calculator Web Service

This is a simple calculator web service that provides basic arithmetic operations via a REST API and a static frontend.

## Running

```bash
pip install -r requirements.txt
python app.py
```

The server will listen on `http://0.0.0.0:8000`.

## API Endpoints

- `GET /health` - Returns `{"status": "ok"}`.
- `GET /api/calculate?a=<num>&b=<num>&op=<add|subtract|multiply|divide>` - Returns JSON with result.

## Frontend

Navigate to `http://localhost:8000` to use the web-based calculator.
