import datetime
import math

class Restaurant:
    def __init__(self, core):
        self.core = core
        self.db = core.orm.use("restaurant")
        self.review_db = core.orm.use("review_summary")
        self.menu_db = core.orm.use("menu")

    def get(self, id):
        return self.db.get(id=id)

    def search(self, category_id="", region_lat=0, region_lng=0, radius=0, keyword="", group_only=False, min_rating=0, parking_only=False, price_min=0, price_max=0, open_now=False, trust_only=False, page=1, dump=20, orderby="rating", order="DESC"):
        import peewee as pw
        orm_model = self.db.orm

        query = orm_model.select()
        conditions = []

        if category_id:
            conditions.append(orm_model.category_id == category_id)
        if group_only:
            conditions.append(orm_model.group_available == True)
        if parking_only:
            conditions.append(orm_model.parking == True)
        if min_rating > 0:
            conditions.append(orm_model.rating >= min_rating)
        if price_min > 0:
            conditions.append(orm_model.max_price >= price_min)
        if price_max > 0:
            conditions.append(orm_model.min_price <= price_max)
        if keyword:
            menu_orm = self.menu_db.orm
            menu_ids = menu_orm.select(menu_orm.restaurant_id).where(menu_orm.name.contains(keyword))
            conditions.append(
                (orm_model.name.contains(keyword)) | (orm_model.description.contains(keyword)) | (orm_model.id.in_(menu_ids))
            )

        if conditions:
            query = query.where(*conditions)

        rows = []
        for row in query.order_by(getattr(orm_model, orderby).desc() if order == "DESC" else getattr(orm_model, orderby).asc()).dicts():
            rows.append(dict(row))

        if region_lat and region_lng and radius and radius > 0:
            filtered = []
            for r in rows:
                dist = self._haversine(region_lat, region_lng, r['lat'], r['lng'])
                r['distance'] = round(dist, 2)
                if dist <= radius:
                    filtered.append(r)
            rows = filtered
            if orderby == "distance":
                rows.sort(key=lambda x: x.get('distance', 99999))
        else:
            for r in rows:
                r['distance'] = 0

        if open_now:
            now = datetime.datetime.now().strftime("%H:%M")
            day_of_week = datetime.datetime.now().strftime("%a")
            filtered = []
            for r in rows:
                ot = r.get('open_time', '')
                ct = r.get('close_time', '')
                cd = r.get('closed_days', '')
                if not ot or not ct:
                    r['business_status'] = 'unknown'
                    filtered.append(r)
                    continue
                if day_of_week in cd:
                    continue
                bs = r.get('break_start', '')
                be = r.get('break_end', '')
                if bs and be and bs <= now <= be:
                    continue
                if ot <= now <= ct:
                    r['business_status'] = 'open'
                    filtered.append(r)
            rows = filtered

        if trust_only:
            rows = [r for r in rows if self._calc_trust(r['id']) >= 80]

        total = len(rows)
        start = (page - 1) * dump
        rows = rows[start:start + dump]

        for r in rows:
            r['trust_score'] = self._calc_trust(r['id'])
            if 'business_status' not in r:
                r['business_status'] = self._get_business_status(r)

        return {"rows": rows, "total": total, "page": page, "dump": dump}

    def detail(self, id):
        restaurant = self.db.get(id=id)
        if not restaurant:
            return None
        reviews = self.review_db.rows(restaurant_id=id, orderby="created", order="DESC")
        non_ad_reviews = [r for r in reviews if not r.get('is_ad')]
        menus = self.menu_db.rows(restaurant_id=id)
        signature_menus = sorted(menus, key=lambda x: (not x.get('is_signature', False), x.get('name', '')))
        restaurant['reviews'] = non_ad_reviews
        restaurant['menus'] = signature_menus
        restaurant['trust_score'] = self._calc_trust(id)
        restaurant['business_status'] = self._get_business_status(restaurant)
        return restaurant

    def create(self, data):
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        data['created'] = now
        data['updated'] = now
        return self.db.insert(data)

    def update(self, id, data):
        data['updated'] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.db.update(data, id=id)

    def delete(self, id):
        self.review_db.delete(restaurant_id=id)
        self.menu_db.delete(restaurant_id=id)
        self.db.delete(id=id)

    def count(self, **kwargs):
        return self.db.count(**kwargs) or 0

    def deduplicate(self):
        import peewee as pw
        orm_model = self.db.orm
        all_rows = list(orm_model.select().dicts())

        groups = {}
        for r in all_rows:
            key = (r['name'].strip(), r['address'].strip())
            if key not in groups:
                groups[key] = []
            groups[key].append(dict(r))

        deleted_count = 0
        for key, items in groups.items():
            if len(items) <= 1:
                continue
            items.sort(key=lambda x: x.get('updated', ''), reverse=True)
            keep = items[0]
            for dup in items[1:]:
                self.review_db.delete(restaurant_id=dup['id'])
                self.menu_db.delete(restaurant_id=dup['id'])
                self.db.delete(id=dup['id'])
                deleted_count += 1

        return deleted_count

    def check_duplicate(self, name, address, exclude_id=None):
        import peewee as pw
        orm_model = self.db.orm
        conditions = [orm_model.name == name.strip(), orm_model.address == address.strip()]
        if exclude_id:
            conditions.append(orm_model.id != exclude_id)
        query = orm_model.select().where(*conditions)
        results = [dict(r) for r in query.dicts()]
        return results[0] if results else None

    def migrate_price(self):
        orm_model = self.db.orm
        database = orm_model._meta.database
        added = []
        try:
            database.execute_sql('ALTER TABLE restaurant ADD COLUMN min_price INTEGER DEFAULT 0')
            added.append('min_price')
        except Exception:
            pass
        try:
            database.execute_sql('ALTER TABLE restaurant ADD COLUMN max_price INTEGER DEFAULT 0')
            added.append('max_price')
        except Exception:
            pass
        database.execute_sql("UPDATE restaurant SET min_price=0, max_price=8000 WHERE price_range='low' AND min_price=0 AND max_price=0")
        database.execute_sql("UPDATE restaurant SET min_price=8000, max_price=15000 WHERE price_range='mid' AND min_price=0 AND max_price=0")
        database.execute_sql("UPDATE restaurant SET min_price=15000, max_price=50000 WHERE price_range='high' AND min_price=0 AND max_price=0")
        return {"message": "Migration complete", "columns_added": added}

    def recommend(self, lat, lng, radius=3, limit=10):
        all_rows = []
        orm_model = self.db.orm
        for row in orm_model.select().where(orm_model.rating >= 4.0).dicts():
            r = dict(row)
            dist = self._haversine(lat, lng, r['lat'], r['lng'])
            if dist <= radius:
                r['distance'] = round(dist, 2)
                trust = self._calc_trust(r['id'])
                r['trust_score'] = trust
                r['score'] = r['rating'] * 0.6 + (trust / 100) * 0.4
                all_rows.append(r)
        all_rows.sort(key=lambda x: x['score'], reverse=True)
        return all_rows[:limit]

    def _haversine(self, lat1, lng1, lat2, lng2):
        R = 6371
        dlat = math.radians(lat2 - lat1)
        dlng = math.radians(lng2 - lng1)
        a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng / 2) ** 2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return R * c

    def _calc_trust(self, restaurant_id):
        reviews = self.review_db.rows(restaurant_id=restaurant_id, source="naver_blog")
        if not reviews:
            return -1
        total = len(reviews)
        ad_count = sum(1 for r in reviews if r.get('is_ad'))
        return round((total - ad_count) / total * 100)

    def _get_business_status(self, r):
        ot = r.get('open_time', '')
        ct = r.get('close_time', '')
        if not ot or not ct:
            return 'unknown'
        now = datetime.datetime.now().strftime("%H:%M")
        cd = r.get('closed_days', '')
        day_of_week = datetime.datetime.now().strftime("%a")
        if day_of_week in cd:
            return 'closed'
        bs = r.get('break_start', '')
        be = r.get('break_end', '')
        if bs and be and bs <= now <= be:
            return 'break'
        if ot <= now <= ct:
            return 'open'
        return 'closed'

Model = Restaurant
