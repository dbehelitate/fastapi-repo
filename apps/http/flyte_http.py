# /// script
# requires-python = ">=3.14"
# dependencies = [
#     "flyte>=2.17.2",
# ]
# ///

import flyte
import flyte.app
from pathlib import Path


#BaseHTTP build API vs SimpleHTTPRequestHandler serve files
from http.server import HTTPServer, BaseHTTPRequestHandler

class SimpleHandler(BaseHTTPRequestHandler):
    """Simple HTTP server handler."""

    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(b"<h1>Hello from Plain Python Server!</h1>")

        elif self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"status": "healthy"}')

        else:
            self.send_response(404)
            self.end_headers()

file_name = Path(__file__).name
app_env = flyte.app.AppEnvironment(
    name="server",
    image=flyte.image.from_debian_base(python_version=(3, 14)),
    args=["python", file_name, "--server"],
    port=8000,
    resources=flyte.Resources(cpu="1", memory="512Mi"),
    requires_auth=False,
)


if __name__ == "__main__":
    import sys

    if "--server" in sys.argv:
        server = HTTPServer(("0.0.0.0", 8000), SimpleHandler)
        print("Server running on port 8000")
        server.serve_forever()
    else:
        flyte.init_from_config(root_dir=Path(__file__).parent)
        app = flyte.serve(app_env)
        print(f"App URL: {app.url}")
