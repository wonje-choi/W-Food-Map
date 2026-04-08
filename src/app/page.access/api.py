import bcrypt
import json

session = wiz.model("portal/season/session").use()
fs = wiz.project.fs("data")

def _get_admin_config():
    try:
        return fs.read.json("admin_config.json", default={})
    except Exception:
        return {}

def _save_admin_config(config):
    fs.write.json("admin_config.json", config)

def _get_password_hash():
    config = _get_admin_config()
    if "password_hash" not in config:
        default_hash = bcrypt.hashpw("wonje123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        config["password_hash"] = default_hash
        _save_admin_config(config)
    return config["password_hash"]

def login():
    password = wiz.request.query("password", "")
    if not password:
        wiz.response.status(400, message="비밀번호를 입력해주세요.")

    stored_hash = _get_password_hash()

    if isinstance(password, str):
        password = password.encode('utf-8')
    if isinstance(stored_hash, str):
        hashed = stored_hash.encode('utf-8')
    else:
        hashed = stored_hash

    if not bcrypt.checkpw(password, hashed):
        wiz.response.status(401, message="비밀번호가 올바르지 않습니다.")

    session.set(id="admin", role="admin", name="관리자")
    wiz.response.status(200)

def logout():
    session.clear()
    wiz.response.status(200)

def check():
    role = session.get("role")
    if role == "admin":
        wiz.response.status(200, role="admin")
    wiz.response.status(200, role="guest")

def change_password():
    current = wiz.request.query("current_password", "")
    new_pw = wiz.request.query("new_password", "")

    if not current or not new_pw:
        wiz.response.status(400, message="현재 비밀번호와 새 비밀번호를 입력해주세요.")

    stored_hash = _get_password_hash()
    if isinstance(current, str):
        current = current.encode('utf-8')
    if isinstance(stored_hash, str):
        hashed = stored_hash.encode('utf-8')
    else:
        hashed = stored_hash

    if not bcrypt.checkpw(current, hashed):
        wiz.response.status(401, message="현재 비밀번호가 올바르지 않습니다.")

    new_hash = bcrypt.hashpw(new_pw.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    config = _get_admin_config()
    config["password_hash"] = new_hash
    _save_admin_config(config)

    wiz.response.status(200, message="비밀번호가 변경되었습니다.")
