import peewee as pw

orm = wiz.model("portal/season/orm")
base = orm.base("base")

class Model(base):
    class Meta:
        db_table = "menu"

    id = pw.CharField(max_length=32, primary_key=True)
    restaurant_id = pw.CharField(max_length=32, index=True)
    name = pw.CharField(max_length=128)
    price = pw.IntegerField(default=0)
    is_signature = pw.BooleanField(default=False)
    description = pw.TextField(default="")
