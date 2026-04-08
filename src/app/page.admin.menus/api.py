import json
import datetime

struct = wiz.model("struct")

def restaurants():
    db = struct.orm.use("restaurant")
    rows = db.rows(orderby="name", order="ASC", dump=9999)
    result = [{"id": r["id"], "name": r["name"]} for r in rows]
    wiz.response.status(200, rows=result)

def list():
    page = int(wiz.request.query("page", 1))
    dump = int(wiz.request.query("dump", 20))
    keyword = wiz.request.query("keyword", "")
    restaurant_id = wiz.request.query("restaurant_id", "")
    sort_by = wiz.request.query("sort_by", "name")
    sort_order = wiz.request.query("sort_order", "ASC")

    db = struct.orm.use("menu")
    rest_db = struct.orm.use("restaurant")

    where = dict()
    if restaurant_id:
        where["restaurant_id"] = restaurant_id

    rows = db.rows(page=page, dump=dump, orderby=sort_by, order=sort_order, like=keyword, **where)
    total = db.count(like=keyword, **where)

    restaurants = {}
    try:
        rests = rest_db.rows()
        for r in rests:
            restaurants[r['id']] = r['name']
    except:
        pass

    for row in rows:
        row['restaurant_name'] = restaurants.get(row.get('restaurant_id', ''), '알 수 없음')

    wiz.response.status(200, rows=rows, total=total, page=page)

def create():
    data = wiz.request.query()
    restaurant_id = data.get('restaurant_id', '')
    name = data.get('name', '').strip()

    if not restaurant_id or not name:
        wiz.response.status(400, message="식당과 메뉴명은 필수입니다.")

    if 'price' in data:
        try:
            data['price'] = int(data['price'])
        except:
            data['price'] = 0
    if 'is_signature' in data:
        data['is_signature'] = data['is_signature'] in ('true', 'True', True, '1')

    db = struct.orm.use("menu")
    try:
        db.insert(data)
    except Exception as e:
        wiz.response.status(400, message=str(e))
    wiz.response.status(200)

def update():
    id = wiz.request.query("id", True)
    data = wiz.request.query()
    data.pop('id', None)
    data.pop('restaurant_name', None)

    if 'price' in data:
        try:
            data['price'] = int(data['price'])
        except:
            data['price'] = 0
    if 'is_signature' in data:
        data['is_signature'] = data['is_signature'] in ('true', 'True', True, '1')

    db = struct.orm.use("menu")
    try:
        db.update(data, id=id)
    except Exception as e:
        wiz.response.status(400, message=str(e))
    wiz.response.status(200)

def delete():
    id = wiz.request.query("id", True)
    db = struct.orm.use("menu")
    try:
        db.delete(id=id)
    except Exception as e:
        wiz.response.status(400, message=str(e))
    wiz.response.status(200)

def bulk_delete():
    restaurant_id = wiz.request.query("restaurant_id", True)
    db = struct.orm.use("menu")
    try:
        rows = db.rows(restaurant_id=restaurant_id, dump=9999)
        for row in rows:
            db.delete(id=row['id'])
    except Exception as e:
        wiz.response.status(400, message=str(e))
    wiz.response.status(200, deleted=len(rows))
