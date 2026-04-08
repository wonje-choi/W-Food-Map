struct = wiz.model("struct")

def overview():
    orm = struct.orm

    try:
        total_restaurants = struct.restaurant.count()
    except Exception:
        total_restaurants = 0

    total_reviews = 0
    ad_reviews = 0
    try:
        review_db = orm.use("review_summary")
        total_reviews = review_db.count() or 0
        ad_reviews = review_db.count(is_ad=True) or 0
    except Exception:
        pass

    cat_stats = []
    try:
        category_db = orm.use("category")
        categories = category_db.rows(orderby="name", order="ASC")
        restaurant_db = orm.use("restaurant")
        for cat in categories:
            count = restaurant_db.count(category_id=cat['id']) or 0
            cat_stats.append({"name": cat['name'], "icon": cat.get('icon', ''), "count": count})
    except Exception:
        pass

    total_menus = 0
    try:
        menu_db = orm.use("menu")
        total_menus = menu_db.count() or 0
    except Exception:
        pass

    wiz.response.status(200,
        total_restaurants=total_restaurants,
        total_reviews=total_reviews,
        ad_reviews=ad_reviews,
        total_menus=total_menus,
        category_stats=cat_stats
    )
