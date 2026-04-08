class Struct:
    def __init__(self):
        self.orm = wiz.model("portal/season/orm")
        self.session = wiz.model("portal/season/session").use()

        self._User = wiz.model("struct/user")
        self._Restaurant = wiz.model("struct/restaurant")
        self._Collector = wiz.model("struct/collector")

        self._packages = {}
        self._init_tables()

    def _init_tables(self):
        tables = ["user", "restaurant", "review_summary", "category", "region", "menu", "restaurant_request"]
        for name in tables:
            try:
                db = self.orm.use(name)
                db.orm.create_table(safe=True)
            except Exception:
                pass
        self._init_default_categories()
        self._init_default_regions()

    def _init_default_categories(self):
        db = self.orm.use("category")
        if db.count() > 0:
            return
        import datetime
        categories = [
            {"id": "korean", "name": "한식", "icon": "🍚"},
            {"id": "chinese", "name": "중식", "icon": "🥟"},
            {"id": "japanese", "name": "일식", "icon": "🍣"},
            {"id": "western", "name": "양식", "icon": "🍝"},
            {"id": "cafe", "name": "카페", "icon": "☕"},
            {"id": "snack", "name": "분식", "icon": "🍜"},
            {"id": "chicken", "name": "치킨", "icon": "🍗"},
            {"id": "pizza", "name": "피자", "icon": "🍕"},
            {"id": "fastfood", "name": "패스트푸드", "icon": "🍔"},
            {"id": "meat", "name": "고기", "icon": "🥩"},
            {"id": "seafood", "name": "해산물", "icon": "🦐"},
            {"id": "bar", "name": "술집/바", "icon": "🍺"},
            {"id": "bakery", "name": "베이커리", "icon": "🥐"},
            {"id": "other", "name": "기타", "icon": "🍽️"},
        ]
        for cat in categories:
            try:
                db.insert(cat)
            except Exception:
                pass

    def _init_default_regions(self):
        db = self.orm.use("region")
        if db.count() > 0:
            return
        regions = [
            {"id": "seoul", "name": "서울", "lat": 37.5665, "lng": 126.9780},
            {"id": "busan", "name": "부산", "lat": 35.1796, "lng": 129.0756},
            {"id": "daegu", "name": "대구", "lat": 35.8714, "lng": 128.6014},
            {"id": "incheon", "name": "인천", "lat": 37.4563, "lng": 126.7052},
            {"id": "gwangju", "name": "광주", "lat": 35.1595, "lng": 126.8526},
            {"id": "daejeon", "name": "대전", "lat": 36.3504, "lng": 127.3845},
            {"id": "ulsan", "name": "울산", "lat": 35.5384, "lng": 129.3114},
            {"id": "sejong", "name": "세종", "lat": 36.4800, "lng": 127.0000},
            {"id": "gyeonggi", "name": "경기", "lat": 37.4138, "lng": 127.5183},
            {"id": "gangwon", "name": "강원", "lat": 37.8228, "lng": 128.1555},
            {"id": "chungbuk", "name": "충북", "lat": 36.6357, "lng": 127.4917},
            {"id": "chungnam", "name": "충남", "lat": 36.5184, "lng": 126.8000},
            {"id": "jeonbuk", "name": "전북", "lat": 35.7175, "lng": 127.1530},
            {"id": "jeonnam", "name": "전남", "lat": 34.8161, "lng": 126.4629},
            {"id": "gyeongbuk", "name": "경북", "lat": 36.4919, "lng": 128.8889},
            {"id": "gyeongnam", "name": "경남", "lat": 35.4606, "lng": 128.2132},
            {"id": "jeju", "name": "제주", "lat": 33.4996, "lng": 126.5312},
        ]
        for reg in regions:
            try:
                db.insert(reg)
            except Exception:
                pass

    def db(self, name):
        return self.orm.use(name)

    @property
    def user(self):
        return self._User(self)

    @property
    def restaurant(self):
        return self._Restaurant(self)

    @property
    def collector(self):
        return self._Collector(self)

    def categories(self):
        db = self.orm.use("category")
        return db.rows(orderby="name", order="ASC")

    def regions(self):
        db = self.orm.use("region")
        return db.rows(orderby="name", order="ASC")

    def __getattr__(self, name):
        if name.startswith('_'):
            raise AttributeError(name)
        if name not in self._packages:
            try:
                self._packages[name] = wiz.model(f"portal/{name}/struct")
            except Exception:
                raise AttributeError(f"Package '{name}' not found")
        return self._packages[name]

Model = Struct()
