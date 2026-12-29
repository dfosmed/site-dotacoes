"""Servidor web local para análise e exportação de dotações da SMED."""

from __future__ import annotations

import argparse
import importlib
import json
import mimetypes
import socket
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

import analyzer

BASE_DIR = Path(__file__).resolve().parent
_ANALYZER_LOCK = threading.Lock()
_ANALYZER_MTIME: float | None = None


def _get_analyzer():
    """Retorna o módulo analyzer recarregado caso tenha sido alterado em disco."""
    global _ANALYZER_MTIME
    with _ANALYZER_LOCK:
        mod_path = Path(analyzer.__file__).resolve()
        mtime = mod_path.stat().st_mtime
        if _ANALYZER_MTIME is not None and mtime != _ANALYZER_MTIME:
            importlib.reload(analyzer)
        _ANALYZER_MTIME = mtime
        return analyzer


class DotacaoHandler(BaseHTTPRequestHandler):
    """Manipulador HTTP para assets estáticos e endpoints de análise/exportação."""

    server_version = "SMEDDotacoes/1.0"

    def log_message(self, format: str, *args: object) -> None:
        # Mantém log limpo no console
        pass

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_bytes(self, status: int, content_type: str, data: bytes, extra_headers: dict[str, str] | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/health":
            self._send_json(200, {"status": "ok"})
            return

        rel = "index.html" if parsed.path in ("/", "") else parsed.path.lstrip("/")
        target = (BASE_DIR / rel).resolve()

        # Bloqueia path traversal e impede acesso a scripts .py/.bat
        if BASE_DIR not in target.parents or not target.is_file() or target.suffix.lower() in (".py", ".bat", ".pyc"):
            self._send_json(404, {"error": "Arquivo não encontrado."})
            return

        mime, _ = mimetypes.guess_type(str(target))
        if target.suffix.lower() == ".js":
            mime = "application/javascript; charset=utf-8"
        elif target.suffix.lower() == ".css":
            mime = "text/css; charset=utf-8"
        elif target.suffix.lower() == ".html":
            mime = "text/html; charset=utf-8"
        elif not mime:
            mime = "application/octet-stream"

        self._send_bytes(200, mime, target.read_bytes(), {"Cache-Control": "no-store"})

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > 50 * 1024 * 1024:
            self._send_json(400, {"error": "Tamanho de requisição inválido (máximo 50 MB)."})
            return

        body = self.rfile.read(length)

        if parsed.path == "/api/analyze":
            qs = parse_qs(parsed.query)
            sheet_name = qs.get("sheet", [None])[0]
            raw_filename = self.headers.get("X-Filename", "planilha.xlsx")
            filename = unquote(raw_filename)
            try:
                result = _get_analyzer().parse_spreadsheet(body, sheet_name=sheet_name, filename=filename)
                self._send_json(200, result)
            except Exception as exc:
                self._send_json(400, {"error": f"Não foi possível analisar a planilha: {exc}"})
            return

        if parsed.path == "/api/export":
            try:
                payload = json.loads(body.decode("utf-8"))
                analysis = payload.get("analysis")
                saldos = payload.get("saldos") or {}
                encargos = payload.get("encargos") or {}
                encargos_lancamentos = payload.get("encargos_lancamentos")
                if not isinstance(analysis, dict):
                    raise ValueError("Dados de análise ausentes.")
                xlsx_bytes = _get_analyzer().build_export_workbook(
                    analysis,
                    saldos=saldos,
                    encargos=encargos,
                    encargos_lancamentos=encargos_lancamentos,
                )
                out_name = payload.get("output_filename") or "SMED_Resumo_Dotacoes.xlsx"
                out_name = "".join(c for c in out_name if c.isalnum() or c in ("_", "-", ".")).strip() or "SMED_Resumo_Dotacoes.xlsx"
                if not out_name.lower().endswith(".xlsx"):
                    out_name += ".xlsx"
                self._send_bytes(
                    200,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    xlsx_bytes,
                    {
                        "Content-Disposition": f'attachment; filename="{out_name}"',
                        "Cache-Control": "no-store",
                    },
                )
            except Exception as exc:
                self._send_json(400, {"error": f"Erro ao gerar Excel: {exc}"})
            return

        self._send_json(404, {"error": "Rota não encontrada."})


def pick_port(preferred: int = 8765) -> int:
    """Retorna a porta preferida se livre, ou uma porta efêmera disponível."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if s.connect_ex(("127.0.0.1", preferred)) != 0:
            return preferred
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def main() -> None:
    parser = argparse.ArgumentParser(description="Servidor local SMED Dotações")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()

    port = pick_port(args.port)
    httpd = ThreadingHTTPServer(("127.0.0.1", port), DotacaoHandler)
    url = f"http://127.0.0.1:{port}"
    print(f"Servidor SMED Dotações ativo em: {url}")
    print("Pressione Ctrl+C para encerrar.")

    if not args.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
