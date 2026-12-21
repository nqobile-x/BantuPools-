"""Static server for the browser tests.

python -m http.server only queues 5 connections, so parallel tests can be refused.
"""
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


class Server(ThreadingHTTPServer):
    request_queue_size = 128
    daemon_threads = True


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


Server(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()
