import peewee as pw

orm = wiz.model("portal/season/orm")
base = orm.base("base")

class Model(base):
    class Meta:
        db_table = "category"

    id = pw.CharField(max_length=32, primary_key=True)
    name = pw.CharField(max_length=64, unique=True)
    icon = pw.CharField(max_length=16, default="")
