import json
import datetime

struct = wiz.model("struct")

def list():
    page = int(wiz.request.query("page", 1))
    dump = int(wiz.request.query("dump", 20))
    keyword = wiz.request.query("keyword", "")
    show_all = wiz.request.query("show_all", "")

    db = struct.orm.use("review_summary")
    rest_db = struct.orm.use("restaurant")

    where = dict()
    if show_all != "true":
        where["is_ad"] = True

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

def stats():
    db = struct.orm.use("review_summary")
    rest_db = struct.orm.use("restaurant")

    total = db.count()
    ad_count = db.count(is_ad=True)
    ratio = round((ad_count / total * 100), 1) if total > 0 else 0

    # 식당별 광고 비율 TOP 10
    restaurants = {}
    try:
        rests = rest_db.rows()
        for r in rests:
            restaurants[r['id']] = r['name']
    except:
        pass

    top_ad_restaurants = []
    try:
        all_reviews = db.rows(dump=9999)
        rest_stats = {}
        for rv in all_reviews:
            rid = rv.get('restaurant_id', '')
            if rid not in rest_stats:
                rest_stats[rid] = {'total': 0, 'ad': 0}
            rest_stats[rid]['total'] += 1
            if rv.get('is_ad'):
                rest_stats[rid]['ad'] += 1

        for rid, st in rest_stats.items():
            if st['ad'] > 0:
                top_ad_restaurants.append({
                    'restaurant_name': restaurants.get(rid, '알 수 없음'),
                    'total': st['total'],
                    'ad_count': st['ad'],
                    'ratio': round(st['ad'] / st['total'] * 100, 1)
                })
        top_ad_restaurants.sort(key=lambda x: x['ad_count'], reverse=True)
        top_ad_restaurants = top_ad_restaurants[:10]
    except:
        pass

    wiz.response.status(200, total=total, ad_count=ad_count, ratio=ratio, top_ad_restaurants=top_ad_restaurants)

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

def bulk_toggle():
    ids_str = wiz.request.query("ids", "")
    action = wiz.request.query("action", "")

    if not ids_str or not action:
        wiz.response.status(400, message="ids와 action이 필요합니다.")

    ids = [x.strip() for x in ids_str.split(",") if x.strip()]
    new_val = action == "mark_ad"

    db = struct.orm.use("review_summary")
    count = 0
    for id in ids:
        try:
            db.update(dict(is_ad=new_val), id=id)
            count += 1
        except:
            pass

    wiz.response.status(200, updated=count)

def delete():
    id = wiz.request.query("id", True)
    db = struct.orm.use("review_summary")
    try:
        db.delete(id=id)
    except Exception as e:
        wiz.response.status(400, message=str(e))
    wiz.response.status(200)
