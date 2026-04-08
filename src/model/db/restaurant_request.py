import peewee as pw

orm = wiz.model("portal/season/orm")
base = orm.base("base")

class Model(base):
    class Meta:
        db_table = "restaurant_request"

    id = pw.CharField(max_length=32, primary_key=True)
    name = pw.CharField(max_length=128)
    address = pw.CharField(max_length=256, default="")
    lat = pw.FloatField(default=0.0)
    lng = pw.FloatField(default=0.0)
    phone = pw.CharField(max_length=20, default="")
    category_id = pw.CharField(max_length=32, default="")
    naver_place_id = pw.CharField(max_length=256, default="")
    description = pw.TextField(default="")
    requester_note = pw.TextField(default="")
    naver_data = pw.TextField(default="")
    status = pw.CharField(max_length=16, default="pending", index=True)
    admin_note = pw.TextField(default="")
    created = pw.DateTimeField(index=True)
    updated = pw.DateTimeField()
