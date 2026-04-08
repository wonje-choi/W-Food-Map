import json
import datetime

struct = wiz.model("struct")

def regions():
    rows = struct.regions()
    wiz.response.status(200, rows=rows)

def categories():
    rows = struct.categories()
    wiz.response.status(200, rows=rows)

def search():
    category_id = wiz.request.query("category_id", "")
    region_lat = float(wiz.request.query("region_lat", 0))
    region_lng = float(wiz.request.query("region_lng", 0))
    radius = float(wiz.request.query("radius", 0))
    keyword = wiz.request.query("keyword", "")
    group_only = wiz.request.query("group_only", "") == "1"
    parking_only = wiz.request.query("parking_only", "") == "1"
    open_now = wiz.request.query("open_now", "") == "1"
    min_rating = float(wiz.request.query("min_rating", 0))
    price_min = int(wiz.request.query("price_min", 0))
    price_max = int(wiz.request.query("price_max", 0))
    trust_only = wiz.request.query("trust_only", "") == "1"
    orderby = wiz.request.query("orderby", "rating")
    page = int(wiz.request.query("page", 1))
    dump = int(wiz.request.query("dump", 50))

    result = struct.restaurant.search(
        category_id=category_id,
        region_lat=region_lat,
        region_lng=region_lng,
        radius=radius,
        keyword=keyword,
        group_only=group_only,
        parking_only=parking_only,
        open_now=open_now,
        min_rating=min_rating,
        price_min=price_min,
        price_max=price_max,
        trust_only=trust_only,
        orderby=orderby,
        page=page,
        dump=dump
    )
    wiz.response.status(200, **result)

def detail():
    id = wiz.request.query("id", True)
    result = struct.restaurant.detail(id)
    if not result:
        wiz.response.status(404, message="식당을 찾을 수 없습니다.")
    wiz.response.status(200, **result)

def favorites():
    ids_str = wiz.request.query("ids", "")
    if not ids_str:
        wiz.response.status(200, rows=[])
    ids = [x.strip() for x in ids_str.split(",") if x.strip()]
    rows = []
    for rid in ids:
        r = struct.restaurant.get(rid)
        if r:
            rows.append(r)
    wiz.response.status(200, rows=rows)

def recommend():
    lat = float(wiz.request.query("lat", 37.5665))
    lng = float(wiz.request.query("lng", 126.9780))
    radius = float(wiz.request.query("radius", 3))
    rows = struct.restaurant.recommend(lat, lng, radius)
    wiz.response.status(200, rows=rows)

def naver_search():
    keyword = wiz.request.query("keyword", True)

    fs = wiz.project.fs("data")
    config = {}
    if fs.exists("naver_config.json"):
        config = fs.read.json("naver_config.json", default={})

    client_id = config.get("client_id", "")
    client_secret = config.get("client_secret", "")

    if not client_id or not client_secret:
        wiz.response.status(400, message="네이버 API 키가 설정되지 않았습니다.")

    results = struct.collector.search_naver(keyword, client_id, client_secret)
    wiz.response.status(200, rows=results)

def create_request():
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    request_db = struct.orm.use("restaurant_request")

    name = wiz.request.query("name", True)
    naver_place_id = wiz.request.query("naver_place_id", "")

    if naver_place_id:
        try:
            existing = request_db.count(naver_place_id=naver_place_id, status="pending")
            if existing and existing > 0:
                wiz.response.status(400, message="이미 등록 요청된 식당입니다.")
        except Exception:
            pass

    try:
        request_data = {
            'name': name,
            'address': wiz.request.query("address", ""),
            'lat': float(wiz.request.query("lat", 0)),
            'lng': float(wiz.request.query("lng", 0)),
            'phone': wiz.request.query("phone", ""),
            'category_id': wiz.request.query("category_id", ""),
            'naver_place_id': naver_place_id,
            'description': wiz.request.query("description", ""),
            'requester_note': wiz.request.query("requester_note", ""),
            'naver_data': wiz.request.query("naver_data", "{}"),
            'status': 'pending',
            'created': now,
            'updated': now,
        }
        rid = request_db.insert(request_data)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200, id=rid)
