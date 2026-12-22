"""Минимальный локальный HTTP-эмулятор REST CRM для лабораторной работы."""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

CRM_DB = {"contacts": [], "deals": []}


class CRMRequestHandler(BaseHTTPRequestHandler):
    """Обработчик GET-состояния и двух методов создания CRM-записей."""

    def _send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802 — имя задано интерфейсом BaseHTTPRequestHandler
        if urlparse(self.path).path == "/":
            self._send_json({"status": "CRM Mock Server is running", "database": CRM_DB})
        else:
            self._send_json({"error": "Not found"}, 404)

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path.removesuffix(".json")
        length = int(self.headers.get("Content-Length", "0"))
        try:
            request_data = json.loads(self.rfile.read(length) or b"{}")
            fields = request_data.get("fields", request_data)
            if path.endswith("/crm.contact.add"):
                collection, label = "contacts", "контакт"
            elif path.endswith("/crm.deal.add"):
                collection, label = "deals", "сделка"
            else:
                self._send_json({"error": "Unknown CRM method"}, 404)
                return
            new_id = len(CRM_DB[collection]) + 1
            record = {"ID": new_id, **fields}
            CRM_DB[collection].append(record)
            print(f"[CRM] Создан {label} ID={new_id}: {json.dumps(record, ensure_ascii=False)}", flush=True)
            self._send_json({"result": new_id})
        except (json.JSONDecodeError, AttributeError, TypeError) as error:
            self._send_json({"error": f"Invalid JSON payload: {error}"}, 400)

    def log_message(self, format_string: str, *args: object) -> None:
        print(f"[HTTP] {self.address_string()} — {format_string % args}", flush=True)


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8080), CRMRequestHandler)
    print("CRM Mock Server: http://127.0.0.1:8080/ (остановка: Ctrl+C)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nCRM Mock Server остановлен.", flush=True)
    finally:
        server.server_close()
