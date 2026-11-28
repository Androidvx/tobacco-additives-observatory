#!/usr/bin/env python3
"""Simple local HTTP server to run the static web application without file:// CORS restrictions."""

from __future__ import annotations

import argparse
import functools
import http.server
import socketserver
from pathlib import Path

WEB_DIR = Path(__file__).resolve().parent / "web"


def main() -> None:
    parser = argparse.ArgumentParser(description="Serve the Tobacco Additives Interactive Map locally.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(WEB_DIR))
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer((args.host, args.port), handler) as httpd:
        print(f"Observatório disponível em: http://{args.host}:{args.port}/")
        print("Pressione Ctrl+C para encerrar.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServidor encerrado.")


if __name__ == "__main__":
    main()
