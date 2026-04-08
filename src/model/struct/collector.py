import datetime
import json
import re
import time

class Collector:
    def __init__(self, core):
        self.core = core
        self.db_restaurant = core.orm.use("restaurant")
        self.db_review = core.orm.use("review_summary")
        self.db_menu = core.orm.use("menu")

        self.ad_keywords = [
            "소정의 원고료", "제공받아", "협찬", "광고", "체험단",
            "원고료를 받아", "무상으로 제공", "대가를 받", "업체로부터",
            "제공 받아", "소정의 대가", "지원받아", "초대받아"
        ]

        self.CATEGORY_KEYWORDS = {
            "korean": ["한식 맛집", "한정식", "국밥", "비빔밥", "찌개", "백반", "칼국수", "냉면", "삼계탕", "설렁탕", "불고기"],
            "chinese": ["중식 맛집", "중국집", "짜장면", "짬뽕", "탕수육", "마라탕", "양꼬치", "중화요리"],
            "japanese": ["일식 맛집", "초밥", "라멘", "돈카츠", "우동", "일본음식", "사시미", "오마카세"],
            "western": ["양식 맛집", "파스타", "스테이크", "이탈리안", "프렌치", "브런치", "리조또"],
            "cafe": ["카페 맛집", "커피 맛집", "디저트 카페", "브런치 카페", "베이커리 카페", "커피숍"],
            "snack": ["분식 맛집", "떡볶이", "김밥", "라면 맛집", "순대", "만두"],
            "chicken": ["치킨 맛집", "닭강정", "통닭", "프라이드치킨", "양념치킨", "치킨집"],
            "pizza": ["피자 맛집", "화덕피자", "피자집", "피자 배달"],
            "fastfood": ["패스트푸드", "햄버거 맛집", "버거", "샌드위치", "핫도그"],
            "meat": ["고기 맛집", "삼겹살", "갈비", "소고기", "구이 맛집", "한우", "돼지갈비", "양갈비", "곱창"],
            "seafood": ["해산물 맛집", "횟집", "회 맛집", "해물탕", "조개구이", "랍스터", "새우"],
            "bar": ["술집 맛집", "주점", "호프", "이자카야", "와인바", "포차"],
            "bakery": ["베이커리 맛집", "빵집", "제과점", "케이크", "크로아상"],
            "other": ["맛집", "레스토랑", "음식점", "푸드코트", "뷔페"],
        }

        self.REGIONS = ["서울", "부산", "대구", "인천", "광주", "대전", "울산", "세종", "수원", "성남", "고양", "용인", "창원", "청주", "전주", "포항", "제주"]

        self.SUB_AREAS = [
            "강남", "홍대", "이태원", "명동", "종로", "신촌", "건대", "잠실", "강서", "마포",
            "해운대", "서면", "광안리", "동성로", "분당", "일산", "판교", "천안", "김해"
        ]

    def is_ad_content(self, text):
        if not text:
            return False
        text_lower = text.lower()
        for kw in self.ad_keywords:
            if kw in text_lower:
                return True
        return False

    def _search_naver_local(self, query, client_id, client_secret):
        import urllib.request
        import urllib.parse

        encoded_query = urllib.parse.quote(query)
        url = f"https://openapi.naver.com/v1/search/local.json?query={encoded_query}&display=5&start=1&sort=comment"

        req = urllib.request.Request(url)
        req.add_header("X-Naver-Client-Id", client_id)
        req.add_header("X-Naver-Client-Secret", client_secret)

        try:
            response = urllib.request.urlopen(req, timeout=10)
            body = response.read().decode('utf-8')
            data = json.loads(body)
            return data.get('items', [])
        except Exception:
            return []

    def _parse_naver_item(self, item, category_id=""):
        name = re.sub(r'<[^>]+>', '', item.get('title', ''))
        address = item.get('roadAddress', '') or item.get('address', '')
        mapx = int(item.get('mapx', 0))
        mapy = int(item.get('mapy', 0))
        lat = mapy / 10000000.0 if mapy > 1000 else float(mapy)
        lng = mapx / 10000000.0 if mapx > 1000 else float(mapx)

        cat = category_id if category_id else self._map_category(item.get('category', ''))

        return {
            'name': name,
            'address': address,
            'lat': lat,
            'lng': lng,
            'phone': item.get('telephone', ''),
            'description': item.get('description', ''),
            'naver_place_id': item.get('link', ''),
            'category_id': cat,
        }

    def _merge_data(self, existing, new_data):
        merge_fields = ['phone', 'description', 'lat', 'lng', 'category_id', 'naver_place_id', 'rating', 'review_count', 'open_time', 'close_time', 'break_start', 'break_end', 'closed_days', 'thumbnail', 'min_price', 'max_price', 'price_range']
        merged = {}
        for field in merge_fields:
            old_val = existing.get(field, '')
            new_val = new_data.get(field, '')
            if new_val and (not old_val or old_val == '' or old_val == 0 or old_val == '0'):
                merged[field] = new_val
        return merged

    def save_restaurant(self, data):
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        naver_id = data.get('naver_place_id', '')

        existing = None
        if naver_id:
            try:
                rows = []
                orm_model = self.db_restaurant.orm
                for row in orm_model.select().where(orm_model.naver_place_id == naver_id).dicts():
                    rows.append(dict(row))
                if rows:
                    existing = rows[0]
            except Exception:
                pass

        if not existing:
            name = data.get('name', '').strip()
            address = data.get('address', '').strip()
            if name and address:
                try:
                    orm_model = self.db_restaurant.orm
                    rows = []
                    for row in orm_model.select().where((orm_model.name == name) & (orm_model.address == address)).dicts():
                        rows.append(dict(row))
                    if rows:
                        existing = rows[0]
                except Exception:
                    pass

        if existing:
            merged = self._merge_data(existing, data)
            if merged:
                merged['updated'] = now
                self.db_restaurant.update(merged, id=existing['id'])
            return existing['id']
        else:
            data['created'] = now
            data['updated'] = now
            return self.db_restaurant.insert(data)

    def save_review(self, restaurant_id, review_data):
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        review_data['restaurant_id'] = restaurant_id
        review_data['is_ad'] = self.is_ad_content(review_data.get('content_summary', ''))
        review_data['created'] = now
        return self.db_review.insert(review_data)

    def save_menu(self, restaurant_id, menu_data):
        menu_data['restaurant_id'] = restaurant_id
        return self.db_menu.insert(menu_data)

    def collect_from_naver_api(self, query, region="", client_id="", client_secret=""):
        if not client_id or not client_secret:
            return {"error": "네이버 API 키가 설정되지 않았습니다."}

        results = []
        search_query = f"{region} {query}" if region else query
        items = self._search_naver_local(search_query, client_id, client_secret)

        for item in items:
            restaurant_data = self._parse_naver_item(item)
            rid = self.save_restaurant(restaurant_data)
            results.append({"id": rid, "name": restaurant_data['name']})
            self._collect_blog_reviews(restaurant_data['name'], restaurant_data['address'], rid, client_id, client_secret)

        return {"success": True, "count": len(results), "results": results}

    def batch_collect(self, category_id, client_id, client_secret):
        if not client_id or not client_secret:
            return {"error": "네이버 API 키가 설정되지 않았습니다."}

        keywords = self.CATEGORY_KEYWORDS.get(category_id, ["맛집"])
        seen_ids = set()

        existing = set()
        try:
            orm_model = self.db_restaurant.orm
            for row in orm_model.select(orm_model.naver_place_id).where(orm_model.naver_place_id != "").dicts():
                existing.add(row['naver_place_id'])
        except Exception:
            pass

        results = []
        errors = 0

        for region in self.REGIONS:
            for kw in keywords:
                query = f"{region} {kw}"
                items = self._search_naver_local(query, client_id, client_secret)
                for item in items:
                    nid = item.get('link', '')
                    if nid and (nid in seen_ids or nid in existing):
                        continue
                    if nid:
                        seen_ids.add(nid)
                    try:
                        data = self._parse_naver_item(item, category_id)
                        if data['lat'] == 0 or data['lng'] == 0:
                            continue
                        rid = self.save_restaurant(data)
                        results.append({"id": rid, "name": data['name']})
                    except Exception:
                        errors += 1
                time.sleep(0.1)

        for area in self.SUB_AREAS:
            for kw in keywords[:5]:
                query = f"{area} {kw}"
                items = self._search_naver_local(query, client_id, client_secret)
                for item in items:
                    nid = item.get('link', '')
                    if nid and (nid in seen_ids or nid in existing):
                        continue
                    if nid:
                        seen_ids.add(nid)
                    try:
                        data = self._parse_naver_item(item, category_id)
                        if data['lat'] == 0 or data['lng'] == 0:
                            continue
                        rid = self.save_restaurant(data)
                        results.append({"id": rid, "name": data['name']})
                    except Exception:
                        errors += 1
                time.sleep(0.1)

        return {"success": True, "count": len(results), "errors": errors, "category_id": category_id}

    def search_naver(self, keyword, client_id, client_secret):
        if not client_id or not client_secret:
            return []

        items = self._search_naver_local(keyword, client_id, client_secret)
        results = []
        for item in items:
            nid = item.get('link', '')
            in_db = False
            if nid:
                try:
                    orm_model = self.db_restaurant.orm
                    count = orm_model.select().where(orm_model.naver_place_id == nid).count()
                    if count > 0:
                        in_db = True
                except Exception:
                    pass

            data = self._parse_naver_item(item)
            data['in_db'] = in_db
            data['naver_category'] = item.get('category', '')
            results.append(data)
        return results

    def _collect_blog_reviews(self, name, address, restaurant_id, client_id, client_secret):
        import urllib.request
        import urllib.parse

        query = f"{name} {address.split()[0] if address else ''} 맛집 후기"
        encoded_query = urllib.parse.quote(query)
        url = f"https://openapi.naver.com/v1/search/blog.json?query={encoded_query}&display=10&sort=sim"

        req = urllib.request.Request(url)
        req.add_header("X-Naver-Client-Id", client_id)
        req.add_header("X-Naver-Client-Secret", client_secret)

        try:
            response = urllib.request.urlopen(req, timeout=10)
            body = response.read().decode('utf-8')
            data = json.loads(body)

            for item in data.get('items', []):
                desc = re.sub(r'<[^>]+>', '', item.get('description', ''))
                review = {
                    'source': 'naver_blog',
                    'content_summary': desc[:500],
                    'blog_url': item.get('link', ''),
                    'rating': 0,
                }
                self.save_review(restaurant_id, review)
        except Exception:
            pass

    def _map_category(self, category_str):
        mapping = {
            '한식': 'korean', '한정식': 'korean', '국밥': 'korean',
            '중식': 'chinese', '중국': 'chinese',
            '일식': 'japanese', '초밥': 'japanese', '라멘': 'japanese',
            '양식': 'western', '이탈리안': 'western', '프렌치': 'western',
            '카페': 'cafe', '커피': 'cafe', '디저트': 'cafe',
            '분식': 'snack', '떡볶이': 'snack',
            '치킨': 'chicken',
            '피자': 'pizza',
            '패스트푸드': 'fastfood', '버거': 'fastfood', '햄버거': 'fastfood',
            '고기': 'meat', '삼겹살': 'meat', '갈비': 'meat', '소고기': 'meat', '구이': 'meat',
            '해산물': 'seafood', '횟집': 'seafood', '수산': 'seafood',
            '술집': 'bar', '주점': 'bar', '호프': 'bar',
            '베이커리': 'bakery', '빵': 'bakery',
        }
        for keyword, cat_id in mapping.items():
            if keyword in category_str:
                return cat_id
        return 'other'

Model = Collector
