import peewee as pw

orm = wiz.model("portal/season/orm")
base = orm.base("base")

class Model(base):
    class Meta:
        db_table = "review_summary"

    id = pw.CharField(max_length=32, primary_key=True)
    restaurant_id = pw.CharField(max_length=32, index=True)
    source = pw.CharField(max_length=16, default="naver_blog")
    content_summary = pw.TextField(default="")
    is_ad = pw.BooleanField(default=False)
    rating = pw.FloatField(default=0.0)
    blog_url = pw.TextField(default="")
    created = pw.DateTimeField(index=True)
