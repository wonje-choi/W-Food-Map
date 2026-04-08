import peewee as pw

orm = wiz.model("portal/season/orm")
base = orm.base("base")

class Model(base):
    class Meta:
        db_table = "restaurant"

    id = pw.CharField(max_length=32, primary_key=True)
    name = pw.CharField(max_length=128)
    address = pw.CharField(max_length=256, default="")
    lat = pw.FloatField(default=0.0)
    lng = pw.FloatField(default=0.0)
    phone = pw.CharField(max_length=20, default="")
    category_id = pw.CharField(max_length=32, default="", index=True)
    naver_place_id = pw.CharField(max_length=64, default="", index=True)
    rating = pw.FloatField(default=0.0, index=True)
    review_count = pw.IntegerField(default=0)
    group_available = pw.BooleanField(default=False)
    parking = pw.BooleanField(default=False)
    price_range = pw.CharField(max_length=16, default="")
    min_price = pw.IntegerField(default=0)
    max_price = pw.IntegerField(default=0)
    thumbnail = pw.TextField(default="")
    description = pw.TextField(default="")
    open_time = pw.CharField(max_length=5, default="")
    close_time = pw.CharField(max_length=5, default="")
    break_start = pw.CharField(max_length=5, default="")
    break_end = pw.CharField(max_length=5, default="")
    closed_days = pw.CharField(max_length=64, default="")
    created = pw.DateTimeField(index=True)
    updated = pw.DateTimeField()
