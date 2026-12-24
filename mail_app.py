# -*- coding: utf-8 -*-
import os, sys, csv, io, socket, threading, webbrowser
from flask import Flask, request, jsonify, Response
import enterprise_core as core

core.APP_SLOT = "ruby_orig"
BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
app = Flask(__name__)
APP_LABEL = "Ruby Mail Original"
IS_PERSONAL = True

with open(os.path.join(BASE_DIR, "client_ui.html"), "r", encoding="utf-8") as _f:
    CLIENT_HTML = _f.read()

@app.route("/")
def index(): return Response(CLIENT_HTML, mimetype="text/html")

@app.route("/api/init_app", methods=["POST"])
def api_init():
    em_d = [d["domain"] for d in core.get_emerald_domains()]
    return jsonify({"emerald_domains": em_d, "history": core.load_history(), "otp_history": core.load_otp_history(), "license": core.verify_client_license(app_name=APP_LABEL, is_personal=IS_PERSONAL)})

@app.route("/api/activate_license", methods=["POST"])
def api_act():
    b = request.get_json(force=True, silent=True) or {}
    lic = core.verify_client_license(entered_token=b.get("key",""), app_name=APP_LABEL, is_personal=IS_PERSONAL)
    return jsonify({"ok": lic.get("valid", False), "license": lic})

@app.route("/api/logout_license", methods=["POST"])
def api_out(): return jsonify(core.logout_client_license())

@app.route("/api/reset_counter", methods=["POST"])
def api_rst(): return jsonify(core.reset_confirmed_counters())

@app.route("/api/generate_mail", methods=["POST"])
def api_gen():
    b = request.get_json(force=True, silent=True) or {}
    return jsonify(core.generate_mail_account(b.get("provider","ruby"), b.get("domain",""), b.get("prefix",""), b.get("custom_password","wattoo37"), APP_LABEL, bypass_lic=IS_PERSONAL))

@app.route("/api/check_inbox", methods=["POST"])
def api_chk():
    b = request.get_json(force=True, silent=True) or {}
    return jsonify(core.fetch_inbox(b.get("email",""), APP_LABEL, bypass_lic=IS_PERSONAL))

@app.route("/api/delete_history", methods=["POST"])
def api_del():
    b = request.get_json(force=True, silent=True) or {}
    return jsonify(core.delete_history_item(b.get("email",""), b.get("provider",""), bool(b.get("delete_all"))))

@app.route("/api/update_credentials", methods=["POST"])
def api_upd():
    b = request.get_json(force=True, silent=True) or {}
    return jsonify(core.update_account_credentials(b.get("old_email",""), b.get("new_email",""), b.get("new_password","wattoo37"), APP_LABEL))

@app.route("/api/export_csv_get")
def api_csv():
    buf = io.StringIO(); buf.write("\ufeff"); w = csv.writer(buf)
    w.writerow(["Email", "Password", "OTP", "OTP_Arrived_At", "Confirmed", "Provider", "Created_At"])
    for h in core.load_history():
        w.writerow([h.get("email",""), h.get("password","wattoo37"), h.get("otp",""), h.get("otp_clock",""), "YES" if h.get("verified") else "NO", h.get("provider",""), h.get("created_at","")])
    return Response(buf.getvalue(), mimetype="text/csv; charset=utf-8", headers={"Content-Disposition": "attachment; filename=Saved_Mails_And_OTPs.csv"})

def free_port(p=5081):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if s.connect_ex(("127.0.0.1", p)) != 0: return p
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0)); return s.getsockname()[1]

if __name__ == "__main__":
    pt = free_port(5081); url = f"http://127.0.0.1:{pt}"
    threading.Thread(target=lambda: app.run(host="127.0.0.1", port=pt, debug=False, use_reloader=False, threaded=True), daemon=True).start()
    try:
        import webview
        webview.create_window(APP_LABEL, url, width=990, height=790, background_color="#000000")
        webview.start()
    except Exception:
        webbrowser.open(url); threading.Event().wait()
