import urllib.request, urllib.error, socket, ssl
URL = "https://www.youtube.com/feeds/videos.xml?channel_id=UCPRhsnjTvhylmuQG9UyBUBQ"
print("DIAG start", flush=True)
class LogRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        print("DIAG redirect", code, newurl, flush=True)
        return urllib.request.HTTPRedirectHandler.redirect_request(self, req, fp, code, msg, headers, newurl)
opener = urllib.request.build_opener(LogRedirects)
req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (compatible; asaar-elnaharda-site/1.0)"})
try:
    with opener.open(req, timeout=30) as r:
        body = r.read(2000)
        print("DIAG status", r.status, "final_url", r.geturl(), flush=True)
        print("DIAG content_type", r.headers.get("Content-Type"), flush=True)
        print("DIAG body_head", repr(body[:400]), flush=True)
        print("DIAG body_len_first_read", len(body), flush=True)
except urllib.error.HTTPError as e:
    print("DIAG httperror", e.code, e.reason, flush=True)
    try:
        print("DIAG body_head", repr(e.read(400)), flush=True)
    except Exception as exc:
        print("DIAG bodyerr", exc, flush=True)
except Exception as e:
    print("DIAG exception", type(e).__name__, str(e), flush=True)
print("DIAG end", flush=True)
