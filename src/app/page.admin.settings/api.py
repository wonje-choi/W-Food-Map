import json
import datetime
import bcrypt

struct = wiz.model("struct")

def categories():
    db = struct.orm.use("category")
    rows = db.rows()
    wiz.response.status(200, rows=rows)

def create_category():
    data = wiz.request.query()
    db = struct.orm.use("category")
    try:
        db.insert(data)
    except Exception as e:
        wiz.response.status(400, message=str(e))
    wiz.response.status(200)

def update_category():
    id = wiz.request.query("id", True)
    name = wiz.request.query("name", True)
    icon = wiz.request.query("icon", "")
    db = struct.orm.use("category")
    try:
        db.update(dict(id=id, name=name, icon=icon), id=id)
    except Exception as e:
        wiz.response.status(400, message=str(e))
    wiz.response.status(200)

def delete_category():
    id = wiz.request.query("id", True)
    db = struct.orm.use("category")
    try:
        db.delete(id=id)
    except Exception as e:
        wiz.response.status(400, message=str(e))
    wiz.response.status(200)

def regions():
    db = struct.orm.use("region")
    rows = db.rows()
    wiz.response.status(200, rows=rows)

def create_region():
    data = wiz.request.query()
    db = struct.orm.use("region")
    try:
        db.insert(data)
    except Exception as e:
        wiz.response.status(400, message=str(e))
    wiz.response.status(200)

def update_region():
    id = wiz.request.query("id", True)
    name = wiz.request.query("name", True)
    lat = wiz.request.query("lat", "0")
    lng = wiz.request.query("lng", "0")
    db = struct.orm.use("region")
    try:
        db.update(dict(id=id, name=name, lat=float(lat), lng=float(lng)), id=id)
    except Exception as e:
        wiz.response.status(400, message=str(e))
    wiz.response.status(200)

def delete_region():
    id = wiz.request.query("id", True)
    db = struct.orm.use("region")
    try:
        db.delete(id=id)
    except Exception as e:
        wiz.response.status(400, message=str(e))
    wiz.response.status(200)

def get_naver_config():
    fs = wiz.project.fs("data")
    config = {}
    if fs.exists("naver_config.json"):
        config = fs.read.json("naver_config.json", default={})
    wiz.response.status(200, **config)

def save_naver_config():
    client_id = wiz.request.query("client_id", "")
    client_secret = wiz.request.query("client_secret", "")
    fs = wiz.project.fs("data")
    fs.write.json("naver_config.json", {"client_id": client_id, "client_secret": client_secret})
    wiz.response.status(200)

def change_password():
    current = wiz.request.query("current_password", "")
    new_pw = wiz.request.query("new_password", "")

    if not current or not new_pw:
        wiz.response.status(400, message="현재 비밀번호와 새 비밀번호를 입력해주세요.")

    fs = wiz.project.fs("data")
    config = {}
    try:
        config = fs.read.json("admin_config.json", default={})
    except Exception:
        pass

    if "password_hash" not in config:
        default_hash = bcrypt.hashpw("wonje123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        config["password_hash"] = default_hash
        fs.write.json("admin_config.json", config)

    stored_hash = config["password_hash"]
    if isinstance(current, str):
        current = current.encode('utf-8')
    if isinstance(stored_hash, str):
        hashed = stored_hash.encode('utf-8')
    else:
        hashed = stored_hash

    if not bcrypt.checkpw(current, hashed):
        wiz.response.status(401, message="현재 비밀번호가 올바르지 않습니다.")

    new_hash = bcrypt.hashpw(new_pw.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    config["password_hash"] = new_hash
    fs.write.json("admin_config.json", config)

    wiz.response.status(200, message="비밀번호가 변경되었습니다.")
