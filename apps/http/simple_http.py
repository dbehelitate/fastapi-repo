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
    "Simple HTTP server handler"
    def do_GET(self):
        
        if:
        
        elif:
        
        else:


file_name = Path(__file__).name
app_env =  fkyte.app.AppEnvironment(
    name="",
    image="",
    args=[],
    port=8000
    resources=,
    requires_auth=
)