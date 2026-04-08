import json
import datetime

struct = wiz.model("struct")

def list():
    page = int(wiz.request.query("page", 1))
    dump = int(wiz.request.query("dump", 20))
    keyword = wiz.request.query("keyword", "")
    ad_filter = wiz.request.query("ad_filter", "")
    source_filter = wiz.request.query("source_filter", "")

    db = struct.orm.use("review_summary")
    rest_db = struct.orm.use("restaurant")

    where = dict()
    if ad_filter == "ad":
        where["is_ad"] = True
    elif ad_filter == "normal":
        where["is_ad"] = False
    if source_filter:
        where["source"] = source_filter

    rows = db.rows(page=page, dump=dump, orderby="created", order="DESC", like=keyword, **where)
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

def get():
    id = wiz.request.query("id", True)
    db = struct.orm.use("review_summary")
    rest_db = struct.orm.use("restaurant")

    try:
        row = db.get(id=id)
    except Exception as e:
        wiz.response.status(404, message="리뷰를 찾을 수 없습니다.")

    try:
        rest = rest_db.get(id=row.get('restaurant_id', ''))
        row['restaurant_name'] = rest['name']
    except:
        row['restaurant_name'] = '알 수 없음'

    wiz.response.status(200, data=row)

def update():
    id = wiz.request.query("id", True)
    data = wiz.request.query()
    data.pop('id', None)
    data.pop('restaurant_name', None)

    if 'is_ad' in data:
        data['is_ad'] = data['is_ad'] in ('true', 'True', True, '1')
    if 'rating' in data:
        try:
            data['rating'] = float(data['rating'])
        except:
            data['rating'] = 0.0

    db = struct.orm.use("review_summary")
    try:
        db.update(data, id=id)
    except Exception as e:
        wiz.response.status(400, message=str(e))
    wiz.response.status(200)

def delete():
    id = wiz.request.query("id", True)
    db = struct.orm.use("review_summary")
    try:
        db.delete(id=id)
    except Exception as e:
        wiz.response.status(400, message=str(e))
    wiz.response.status(200)

def toggle_ad():
    id = wiz.request.query("id", True)
    db = struct.orm.use("review_summary")
    try:
        row = db.get(id=id)
    except Exception as e:
        wiz.response.status(404, message="리뷰를 찾을 수 없습니다.")

    new_val = not row.get('is_ad', False)
    try:
        db.update(dict(is_ad=new_val), id=id)
    except Exception as e:
        wiz.response.status(400, message=str(e))
    wiz.response.status(200, is_ad=new_val)

def stats():
    db = struct.orm.use("review_summary")
    total = db.count()
    ad_count = db.count(is_ad=True)
    normal_count = db.count(is_ad=False)
    wiz.response.status(200, total=total, ad_count=ad_count, normal_count=normal_count)
