from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
import sys
import tempfile
import threading
import webbrowser
from engine import calculate_plan
from exporters import write_csv, write_pdf, write_png


def resource_path(relative_path: str) -> str:
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)


UI_DIR = resource_path("ui")


class BioMetricHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=UI_DIR, **kwargs)

    def log_message(self, format, *args):
        pass  # Keep console clean

    def _send_json(self, data: dict, status: int = 200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            content_len = int(self.headers.get("Content-Length", 0))
            if content_len <= 0:
                return self._send_json({"error": "Request body is required"}, 400)
            raw_body = self.rfile.read(content_len).decode("utf-8")
            payload = json.loads(raw_body)
        except (UnicodeDecodeError, json.JSONDecodeError):
            return self._send_json({"error": "Invalid JSON request body"}, 400)

        if not isinstance(payload, dict):
            return self._send_json({"error": "Request body must be a JSON object"}, 400)

        if self.path == "/api/compute":
            try:
                plan = calculate_plan(payload)
            except (TypeError, ValueError, OverflowError):
                return self._send_json({"error": "Invalid profile values"}, 400)
            return self._send_json(plan)

        if self.path.startswith("/api/export/"):
            fmt = self.path.split("/")[-1]
            ext_map = {
                "csv": ("biometriclab-plan.csv", "text/csv; charset=utf-8", write_csv),
                "png": ("biometriclab-summary.png", "image/png", write_png),
                "pdf": ("biometriclab-report.pdf", "application/pdf", write_pdf),
            }
            if fmt not in ext_map:
                return self._send_json({"error": "Unsupported format"}, 400)

            filename, mime_type, writer_fn = ext_map[fmt]
            required_keys = ("profile", "plan", "loggedItems", "totals")
            if any(key not in payload for key in required_keys):
                return self._send_json({"error": "Export payload is incomplete"}, 400)
            tmp_fd, tmp_path = tempfile.mkstemp(suffix=f".{fmt}")
            os.close(tmp_fd)
            try:
                writer_fn(
                    tmp_path,
                    payload["profile"],
                    payload["plan"],
                    payload["loggedItems"],
                    payload["totals"],
                )
                with open(tmp_path, "rb") as f:
                    file_bytes = f.read()
            except (OSError, KeyError, TypeError, ValueError) as exc:
                return self._send_json({"error": f"Unable to generate export: {exc}"}, 400)
            finally:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)

            self.send_response(200)
            self.send_header("Content-Type", mime_type)
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self.send_header("Content-Length", str(len(file_bytes)))
            self.end_headers()
            self.wfile.write(file_bytes)
            return

        self._send_json({"error": "Not found"}, 404)


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), BioMetricHandler)
    port = server.server_address[1]
    url = f"http://127.0.0.1:{port}/index.html"
    print(f"[BioMetricLab] Running at {url} (Press Ctrl+C to stop)")

    threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[BioMetricLab] Server stopped.")
        server.server_close()


if __name__ == "__main__":
    main()