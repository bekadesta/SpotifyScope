import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from model import ROOT, estimate, train


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args):
        super().__init__(*args, directory=ROOT / "web")

    def reply(self, data, status=200):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/genres":
            return self.reply(genres)
        super().do_GET()

    def do_POST(self):
        if self.path != "/estimate":
            return self.send_error(404)
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= 16384:
                raise ValueError
            fields = json.loads(self.rfile.read(length))
            score = estimate(model, genres, fields)
        except (KeyError, ValueError, TypeError, AttributeError, OverflowError):
            return self.reply({"error": "Check the song details and audio values."}, 400)
        self.reply({"score": score})


if __name__ == "__main__":
    model, genres = train()
    with ThreadingHTTPServer(("127.0.0.1", 8765), Handler) as server:
        print("Open http://127.0.0.1:8765", flush=True)
        server.serve_forever()
