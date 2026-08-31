from http.server import SimpleHTTPRequestHandler, HTTPServer

class Handler(SimpleHTTPRequestHandler):

    server_version = "Apache/2.4.62"
    sys_version = ""

    def end_headers(self):
        self.send_header("X-Powered-By", "PHP/8.2.12")
        super().end_headers()

server = HTTPServer(("127.0.0.1", 9000), Handler)

print("Automation Live Test Target")
print("Server: Apache/2.4.62")
print("PHP: 8.2.12")
print("Listening on http://127.0.0.1:9000")

server.serve_forever()
