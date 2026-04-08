import season

class Controller(wiz.controller("base")):
    def __init__(self):
        super().__init__()

        if wiz.session.get("role") != 'admin':
            wiz.response.redirect("/access")
