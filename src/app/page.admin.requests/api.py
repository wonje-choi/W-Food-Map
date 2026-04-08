import json
import datetime

struct = wiz.model("struct")

def categories():
    db = struct.orm.use("category")
    rows = db.rows()
    wiz.response.status(200, rows=rows)

def list():
    status = wiz.request.query("status", "")
    page = int(wiz.request.query("page", 1))
    dump = int(wiz.request.query("dump", 20))
    keyword = wiz.request.query("keyword", "")

    db = struct.orm.use("restaurant_request")
    where = dict()
    if status:
        where["status"] = status

    rows = db.rows(page=page, dump=dump, orderby="created", order="DESC", like=keyword, **where)
    total = db.count(like=keyword, **where)

    # 카테고리 이름 매핑
    cat_db = struct.orm.use("category")
    categories = {}
    try:
        cats = cat_db.rows()
        for c in cats:
            categories[c['id']] = c['name']
    except:
        pass

    for row in rows:
        row['category_name'] = categories.get(row.get('category_id', ''), '')
        if row.get('naver_data'):
            try:
                row['naver_data'] = json.loads(row['naver_data'])
            except:
                pass

    wiz.response.status(200, rows=rows, total=total, page=page)

def detail():
    id = wiz.request.query("id", True)
    db = struct.orm.use("restaurant_request")
    try:
        row = db.get(id=id)
    except Exception as e:
        wiz.response.status(404, message="요청을 찾을 수 없습니다.")

    if row.get('naver_data'):
        try:
            row['naver_data'] = json.loads(row['naver_data'])
        except:
            pass

    cat_db = struct.orm.use("category")
    try:
        cat = cat_db.get(id=row.get('category_id', ''))
        row['category_name'] = cat['name']
    except:
        row['category_name'] = ''

    wiz.response.status(200, data=row)

def approve():
    id = wiz.request.query("id", True)
    category_id = wiz.request.query("category_id", "")
    admin_note = wiz.request.query("admin_note", "")

    req_db = struct.orm.use("restaurant_request")
    try:
        req = req_db.get(id=id)
    except Exception as e:
        wiz.response.status(404, message="요청을 찾을 수 없습니다.")

    if req['status'] != 'pending':
        wiz.response.status(400, message="이미 처리된 요청입니다.")

    # 식당 DB에 추가
    rest_db = struct.orm.use("restaurant")
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    restaurant_data = dict(
        name=req['name'],
        address=req.get('address', ''),
        lat=float(req.get('lat', 0)),
        lng=float(req.get('lng', 0)),
        phone=req.get('phone', ''),
        category_id=category_id if category_id else req.get('category_id', ''),
        naver_place_id=req.get('naver_place_id', ''),
        description=req.get('description', ''),
        business_status='unknown',
        ad_suspected=False,
        trust_score=-1,
        rating=0.0,
        review_count=0,
        created=now,
        updated=now
    )

    try:
        rest_db.insert(restaurant_data)
    except Exception as e:
        wiz.response.status(500, message=str(e))

    # 요청 상태 업데이트
    try:
        req_db.update(dict(status='approved', admin_note=admin_note, updated=now), id=id)
    except Exception as e:
        wiz.response.status(500, message=str(e))

    wiz.response.status(200)

def reject():
    id = wiz.request.query("id", True)
    admin_note = wiz.request.query("admin_note", "")

    req_db = struct.orm.use("restaurant_request")
    try:
        req = req_db.get(id=id)
    except Exception as e:
        wiz.response.status(404, message="요청을 찾을 수 없습니다.")

    if req['status'] != 'pending':
        wiz.response.status(400, message="이미 처리된 요청입니다.")

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        req_db.update(dict(status='rejected', admin_note=admin_note, updated=now), id=id)
    except Exception as e:
        wiz.response.status(500, message=str(e))

    wiz.response.status(200)

def delete():
    id = wiz.request.query("id", True)
    db = struct.orm.use("restaurant_request")
    try:
        db.delete(id=id)
    except Exception as e:
        wiz.response.status(500, message=str(e))
    wiz.response.status(200)

def stats():
    db = struct.orm.use("restaurant_request")
    pending = db.count(status="pending")
    approved = db.count(status="approved")
    rejected = db.count(status="rejected")
    total = db.count()
    wiz.response.status(200, pending=pending, approved=approved, rejected=rejected, total=total)
