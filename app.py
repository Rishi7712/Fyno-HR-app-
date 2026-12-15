"""
Fyno HR – Employment Agreements and Offer Letters (local web app).
Built-in onboarding form → employee list → Generate (CTC, notice…) → PDF → e-sign, all inside this app.

Run:  python app.py        (opens http://127.0.0.1:5050)
"""
import os
import secrets
import sys
import threading
import webbrowser
from datetime import timedelta

from flask import Flask

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)


class _Tee:
    """Also write everything the app prints to app-log.txt (next to app.py), to diagnose start-up problems."""
    def __init__(self, stream, log):
        self.stream, self.log = stream, log

    def write(self, data):
        for target in (self.stream, self.log):
            try:
                target.write(data)
                target.flush()
            except Exception:  # noqa: BLE001
                pass

    def flush(self):
        for target in (self.stream, self.log):
            try:
                target.flush()
            except Exception:  # noqa: BLE001
                pass


if __name__ == "__main__":
    try:
        _log = open(os.path.join(BASE_DIR, "app-log.txt"), "w", encoding="utf-8")
        import datetime as _dt
        _log.write(f"Started {_dt.datetime.now():%d %b %Y %H:%M:%S} · Python {sys.version.split()[0]} · {sys.platform}\n")
        sys.stdout, sys.stderr = _Tee(sys.stdout, _log), _Tee(sys.stderr, _log)
    except OSError:
        pass

from core import db, storage, auth  # noqa: E402
from core.web import bp as web_bp  # noqa: E402
from modules import access, esign, experience_letters, form11, join_form, letterhead, offer_letters, onboarding_invites, people, pf_addition, send_doc, sign_page, stamps  # noqa: E402,E501

VERSION = "17 Nov 2026 (final + Google Form)"


def _secret_key(instance):
    path = os.path.join(instance, "flask.key")
    if not os.path.exists(path):
        with open(path, "w") as f:
            f.write(secrets.token_hex(32))
    with open(path) as f:
        return f.read().strip()


def data_dir():
    """Where logins, settings and documents live – OUTSIDE the app folder, so every new version
    of the app finds them automatically (no copying, no setting up again)."""
    if os.environ.get("FYNO_HR_DATA"):
        return os.environ["FYNO_HR_DATA"]
    base = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), ".local", "share")
    return os.path.join(base, "FynoHR", "data")


def _find_old_data():
    """Data from earlier versions was kept in <app folder>/instance. Find the newest one nearby
    (this folder, or other extracted copies next to it, e.g. in Downloads)."""
    import glob
    here = os.path.join(BASE_DIR, "instance", "hr.sqlite3")
    found = [here] if os.path.exists(here) else []
    parent, grand = os.path.dirname(BASE_DIR), os.path.dirname(os.path.dirname(BASE_DIR))
    for pattern in (os.path.join(parent, "*", "instance", "hr.sqlite3"),
                    os.path.join(parent, "*", "hr-automation", "instance", "hr.sqlite3"),
                    os.path.join(grand, "*", "hr-automation", "instance", "hr.sqlite3"),
                    os.path.join(grand, "*", "*", "hr-automation", "instance", "hr.sqlite3")):
        found += glob.glob(pattern)
    found = [f for f in set(found) if os.path.exists(os.path.join(os.path.dirname(f), "secret.key"))]
    return os.path.dirname(max(found, key=os.path.getmtime)) if found else None


def _default_instance():
    import shutil
    target = data_dir()
    if not os.environ.get("FYNO_HR_DATA") and not os.path.exists(os.path.join(target, "hr.sqlite3")):
        old = _find_old_data()
        if old:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            if os.path.exists(target):
                shutil.rmtree(target)
            shutil.copytree(old, target)
            print(f"  Copied your existing data (logins, settings, documents) from\n    {old}\n  to\n    {target}")
    return target


def create_app(instance_path=None):
    app = Flask(__name__, instance_path=instance_path or _default_instance(),
                template_folder="templates", static_folder="static")
    os.makedirs(app.instance_path, exist_ok=True)
    app.config.update(
        SECRET_KEY=_secret_key(app.instance_path),
        DATABASE=os.path.join(app.instance_path, "hr.sqlite3"),
        FILES_DIR=os.path.join(app.instance_path, "files"),
        AGREEMENT_TEMPLATE=os.path.join(BASE_DIR, "agreement_templates", "employment_agreement.docx"),
        OFFER_TEMPLATE=os.path.join(BASE_DIR, "agreement_templates", "offer_letter.docx"),
        PF_TEMPLATE=os.path.join(BASE_DIR, "agreement_templates", "pf_addition.xlsx"),
        FORM11_TEMPLATE=os.path.join(BASE_DIR, "agreement_templates", "form11.pdf"),
        EXPERIENCE_TEMPLATE=os.path.join(BASE_DIR, "agreement_templates", "experience_letter.docx"),
        LETTERHEAD_PDF=os.path.join(BASE_DIR, "agreement_templates", "letterhead.pdf"),
        MAX_CONTENT_LENGTH=40 * 1024 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Strict",
        PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
        # on a company server behind HTTPS: cookies only over HTTPS
        SESSION_COOKIE_SECURE=os.environ.get("SECURE_COOKIES") == "1",
    )
    if os.environ.get("TRUST_PROXY") == "1":
        # behind nginx / IIS / a load balancer: use the real client IP and https scheme it forwards
        from werkzeug.middleware.proxy_fix import ProxyFix
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
    db.init_db(app)
    storage.init_storage(app)
    auth.init_auth(app)
    app.register_blueprint(auth.bp)
    access.init(app)                      # Team access: email invites, who can sign in
    app.register_blueprint(access.bp)
    app.register_blueprint(web_bp)
    offer_letters.init(app)
    app.register_blueprint(offer_letters.bp)
    onboarding_invites.init(app)
    app.register_blueprint(onboarding_invites.bp)
    join_form.init(app)                   # built-in onboarding form (public /join/<token> links)
    app.register_blueprint(join_form.bp)
    pf_addition.init(app)
    app.register_blueprint(pf_addition.bp)
    esign.init(app)
    app.register_blueprint(esign.bp)
    app.register_blueprint(sign_page.bp)           # public signing page /sign/<token>
    form11.init(app)
    app.register_blueprint(form11.bp)
    people.init(app)
    app.register_blueprint(people.bp)
    experience_letters.init(app)
    app.register_blueprint(experience_letters.bp)
    letterhead.init(app)
    app.register_blueprint(letterhead.bp)
    stamps.init(app)                      # after letterhead/experience: adds columns to their tables
    app.register_blueprint(stamps.bp)
    send_doc.init(app)                    # email any generated document (PDF attached, with CC)
    app.register_blueprint(send_doc.bp)

    import time as _time
    _nav_cache = {"t": 0, "v": {}}

    @app.context_processor
    def _nav():
        from flask import g as _g
        user = getattr(_g, "user", None)
        if not user:
            return {"NAV": {}, "THEME": "light"}
        if _time.time() - _nav_cache["t"] > 20:          # sidebar counts, refreshed at most every 20 s
            try:
                _nav_cache["v"] = people.counts()
            except Exception:  # noqa: BLE001
                _nav_cache["v"] = {}
            _nav_cache["t"] = _time.time()
        return {"NAV": _nav_cache["v"], "THEME": people.theme_for(user)}

    @app.after_request
    def _nav_refresh(resp):
        from flask import request as _rq
        if _rq.method == "POST":
            _nav_cache["t"] = 0        # something changed: recount on the next page
        return resp

    from flask import render_template

    @app.route("/healthz")
    def _healthz():
        return {"ok": True, "version": VERSION}

    @app.context_processor
    def _version():
        return {"APP_VERSION": VERSION}
    from werkzeug.exceptions import HTTPException

    @app.errorhandler(HTTPException)
    def _http_error(e):
        titles = {403: "Not allowed", 404: "Not found", 400: "Request problem", 413: "File too large"}
        return render_template("error.html", code=e.code, title=titles.get(e.code, "Error"),
                               message=e.description), e.code

    @app.template_filter("inr")
    def _inr(v):
        from core.formatting import inr
        try:
            return inr(v)
        except (TypeError, ValueError):
            return v

    @app.template_filter("nicedate")
    def _nicedate(v):
        from core.formatting import format_date
        return format_date(v) or (v or "")

    @app.template_filter("nicets")
    def _nicets(v):
        from datetime import datetime
        try:
            return datetime.fromisoformat(v).strftime("%d %b %Y, %H:%M")
        except (TypeError, ValueError):
            return v or ""

    from core import sheet_sync
    sheet_sync.start_background(app)   # auto-sync from the Google Sheet while the app is running
    return app


if __name__ == "__main__":
    app = create_app()
    port = int(os.environ.get("PORT", 5050))
    host = os.environ.get("HOST", "127.0.0.1")          # company server: HOST=0.0.0.0
    if not os.environ.get("PORT"):
        # laptop: if 5050 is taken by another program, use the next free port instead of failing
        import socket
        for candidate in range(5050, 5071):
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
                try:
                    probe.bind((host, candidate))
                except OSError:
                    continue
            port = candidate
            break
        if port != 5050:
            print(f"\n  Port 5050 is busy (another program is using it), so the app uses port {port}.", flush=True)
    shown = os.environ.get("PUBLIC_URL") or f"http://{'127.0.0.1' if host in ('0.0.0.0', '127.0.0.1') else host}:{port}"
    print(f"\n  Fyno HR Automation - version {VERSION}\n  Running at {shown}"
          f"{'  (listening on all network interfaces)' if host == '0.0.0.0' else ''}\n"
          f"  Data is stored in {app.instance_path}\n  Press Ctrl+C to stop.\n", flush=True)
    if os.environ.get("NO_BROWSER") != "1" and host == "127.0.0.1":
        def _open_when_ready():
            # open the browser only once the app answers (first start can take a while on slow laptops)
            import time
            import urllib.request
            for _ in range(120):
                try:
                    urllib.request.urlopen(f"http://127.0.0.1:{port}/healthz", timeout=2)
                    break
                except Exception:  # noqa: BLE001
                    time.sleep(0.5)
            webbrowser.open(shown)
        threading.Thread(target=_open_when_ready, daemon=True).start()
    try:
        from waitress import serve
        serve(app, host=host, port=port, threads=int(os.environ.get("THREADS", 8)))
    except ImportError:
        app.run(host=host, port=port, debug=False)
