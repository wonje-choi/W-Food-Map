import json
import datetime

struct = wiz.model("struct")

def list():
    page = int(wiz.request.query("page", 1))
    dump = int(wiz.request.query("dump", 20))
    keyword = wiz.request.query("keyword", "")

    result = struct.restaurant.search(keyword=keyword, page=page, dump=dump, orderby="created", order="DESC")
    wiz.response.status(200, **result)

def get():
    id = wiz.request.query("id", True)
    r = struct.restaurant.detail(id)
    if not r:
        wiz.response.status(404, message="식당을 찾을 수 없습니다.")
    wiz.response.status(200, **r)

def create():
    data = wiz.request.query()
    force_merge = data.pop('force_merge', '') == 'true'
    if 'menus' in data:
        menus_str = data.pop('menus')
    else:
        menus_str = '[]'

    # min_price, max_price 타입 변환
    if 'min_price' in data:
        try: data['min_price'] = int(data['min_price'])
        except: data['min_price'] = 0
    if 'max_price' in data:
        try: data['max_price'] = int(data['max_price'])
        except: data['max_price'] = 0

    name = data.get('name', '').strip()
    address = data.get('address', '').strip()
    if name and address:
        existing = struct.restaurant.check_duplicate(name, address)
        if existing:
            if not force_merge:
                wiz.response.status(409, message="이미 등록된 식당입니다.", existing=existing)
            merge_fields = ['phone', 'description', 'lat', 'lng', 'category_id', 'rating', 'review_count', 'open_time', 'close_time', 'break_start', 'break_end', 'closed_days', 'min_price', 'max_price', 'group_available', 'parking', 'thumbnail']
            merged = {}
            for field in merge_fields:
                old_val = existing.get(field, '')
                new_val = data.get(field, '')
                if new_val and (not old_val or old_val == '' or old_val == 0 or old_val == '0'):
                    merged[field] = new_val
                elif new_val and new_val != old_val:
                    merged[field] = new_val
            if merged:
                try:
                    struct.restaurant.update(existing['id'], merged)
                except Exception as e:
                    wiz.response.status(400, message=str(e))
            try:
                menus = json.loads(menus_str) if isinstance(menus_str, str) else menus_str
                for m in menus:
                    m['restaurant_id'] = existing['id']
                    struct.collector.save_menu(existing['id'], m)
            except Exception:
                pass
            wiz.response.status(200, id=existing['id'], merged=True)

    try:
        rid = struct.restaurant.create(data)
    except Exception as e:
        wiz.response.status(400, message=str(e))

    try:
        menus = json.loads(menus_str) if isinstance(menus_str, str) else menus_str
        for m in menus:
            m['restaurant_id'] = rid
            struct.collector.save_menu(rid, m)
    except Exception:
        pass

    wiz.response.status(200, id=rid)

def update():
    id = wiz.request.query("id", True)
    data = wiz.request.query()
    data.pop('id', None)
    menus_str = data.pop('menus', '[]')

    # min_price, max_price 타입 변환
    if 'min_price' in data:
        try: data['min_price'] = int(data['min_price'])
        except: data['min_price'] = 0
    if 'max_price' in data:
        try: data['max_price'] = int(data['max_price'])
        except: data['max_price'] = 0

    try:
        struct.restaurant.update(id, data)
    except Exception as e:
        wiz.response.status(400, message=str(e))

    try:
        menus = json.loads(menus_str) if isinstance(menus_str, str) else menus_str
        menu_db = struct.orm.use("menu")
        menu_db.delete(restaurant_id=id)
        for m in menus:
            m.pop('id', None)
            m['restaurant_id'] = id
            menu_db.insert(m)
    except Exception:
        pass

    wiz.response.status(200)

def delete():
    id = wiz.request.query("id", True)
    try:
        struct.restaurant.delete(id)
    except Exception as e:
        wiz.response.status(400, message=str(e))
    wiz.response.status(200)

def deduplicate():
    try:
        deleted = struct.restaurant.deduplicate()
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, deleted=deleted)

def migrate_price():
    try:
        result = struct.restaurant.migrate_price()
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, **result)

def _load_naver_config():
    fs = wiz.project.fs("data")
    if fs.exists("naver_config.json"):
        return fs.read.json("naver_config.json", default={})
    return {}

def check_naver_config():
    config = _load_naver_config()
    client_id = config.get("client_id", "")
    client_secret = config.get("client_secret", "")
    has_key = bool(client_id and client_secret)
    wiz.response.status(200, has_key=has_key)

def collect():
    query = wiz.request.query("query", True)
    region = wiz.request.query("region", "")
    client_id = wiz.request.query("client_id", "")
    client_secret = wiz.request.query("client_secret", "")

    if not client_id or not client_secret:
        config = _load_naver_config()
        client_id = client_id or config.get("client_id", "")
        client_secret = client_secret or config.get("client_secret", "")

    result = struct.collector.collect_from_naver_api(query, region, client_id, client_secret)
    if "error" in result:
        wiz.response.status(400, message=result["error"])
    wiz.response.status(200, **result)

def batch_collect():
    category_id = wiz.request.query("category_id", True)
    client_id = wiz.request.query("client_id", "")
    client_secret = wiz.request.query("client_secret", "")

    if not client_id or not client_secret:
        config = _load_naver_config()
        client_id = client_id or config.get("client_id", "")
        client_secret = client_secret or config.get("client_secret", "")

    try:
        result = struct.collector.batch_collect(category_id, client_id, client_secret)
    except Exception as e:
        wiz.response.status(500, message=str(e))

    if "error" in result:
        wiz.response.status(400, message=result["error"])
    wiz.response.status(200, **result)
