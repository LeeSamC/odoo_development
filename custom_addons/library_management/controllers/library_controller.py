from odoo import http
from odoo.http import request
from werkzeug.exceptions import Forbidden

class LibraryController(http.Controller):

    @http.route(
        "/api/library/books",
        type="http",
        auth="user",
        methods=["GET"]
    )
    def get_books(self, **kwargs):
        if not request.env.user.has_group("library_management.group_library_user"):
            raise Forbidden()

        books = request.env["library.book"].search_read(
            domain=[("available", "=", True)],
            fields=[
                "id",
                "name",
                "isbn",
                "price",
                "available"
            ],
            limit=100
        )

        return request.make_json_response({
            "data": books,
            "count": len(books)
        })