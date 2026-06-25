from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import json

class CalculatorHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)

        routes = {
            "/add": lambda a, b: a + b,
            "/subtract": lambda a, b: a - b,
            "/multiply": lambda a, b: a * b,
            "/divide": lambda a, b: a / b if b != 0 else None,
        }

        if path not in routes:
            self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Route not found"}).encode())
            return

        try:
            a = float(params["a"][0])
            b = float(params["b"][0])
        except (KeyError, ValueError):
            self.send_response(400)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Missing or invalid a or b"}).encode())
            return

        result = routes[path](a, b)

        if result is None:
            self.send_response(400)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Division by zero"}).encode())
            return

        result = int(result) if result == int(result) else result

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"result": result}).encode())

    def log_message(self, format, *args):
        print(f"[{self.address_string()}] {format % args}")

if __name__ == "__main__":
    server = HTTPServer(("", 5000), CalculatorHandler)
    print("Server running on http://localhost:5000")
    server.serve_forever()