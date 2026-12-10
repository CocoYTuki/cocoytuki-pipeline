"""Run ONCE on your computer to authorize uploads to the Coco y Tuki channel.

Usage:  python get_token.py client_secret.json
It opens the browser, you sign in with the channel's Google account, and it prints
the YT_REFRESH_TOKEN to paste into GitHub → Settings → Secrets → Actions.
Uses only the Python standard library.
"""
import http.server
import json
import sys
import urllib.parse
import urllib.request
import webbrowser

SCOPES = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly"
PORT = 8765


def main() -> None:
    cfg = json.load(open(sys.argv[1]))
    cfg = cfg.get("installed") or cfg.get("web")
    redirect = f"http://localhost:{PORT}"
    url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": cfg["client_id"], "redirect_uri": redirect, "response_type": "code",
        "scope": SCOPES, "access_type": "offline", "prompt": "consent"})

    code_box = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            code_box["code"] = q.get("code", [""])[0]
            self.send_response(200)
            self.end_headers()
            self.wfile.write("Listo. Ya puedes cerrar esta ventana.".encode())

        def log_message(self, *a):
            pass

    print("Abriendo el navegador... inicia sesion con la cuenta del canal Coco y Tuki.")
    webbrowser.open(url)
    http.server.HTTPServer(("localhost", PORT), Handler).handle_request()

    data = urllib.parse.urlencode({
        "code": code_box["code"], "client_id": cfg["client_id"], "client_secret": cfg["client_secret"],
        "redirect_uri": redirect, "grant_type": "authorization_code"}).encode()
    tok = json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", data))
    print("\nYT_CLIENT_ID     =", cfg["client_id"])
    print("YT_CLIENT_SECRET =", cfg["client_secret"])
    print("YT_REFRESH_TOKEN =", tok["refresh_token"])


if __name__ == "__main__":
    main()
