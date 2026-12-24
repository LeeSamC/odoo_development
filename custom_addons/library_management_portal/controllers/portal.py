from odoo import http
from odoo.http import request

from odoo.addons.portal.controllers.portal import (
    CustomerPortal,
    pager as portal_pager
)

from werkzeug.exceptions import Forbidden, NotFound

class LibraryCustomerPortal(CustomerPortal):
    def _check_library_access(self):
        user = request.env.user

        allowed = (
            user.has_group("base.group_portal")
            or user.has_group("library_management.group_library_user")
        )

        if not allowed:
            raise Forbidden()

    def _get_own_loan_domain(self):
        return [
            (
                "member_id",
                "=",
                request.env.user.partner_id.id,
            )
        ]

    @http.route(
        [
            "/my/library/books",
            "/my/library/books/page/<int:page>",
        ],
        type="http",
        auth="user",
        website=True,
        methods=["GET"],
    )
    def library_books(self, page=1,search="", **kwargs):
        self._check_library_access()

        Book = request.env["library.book"]

        search = (search or "").strip()[:100]

        domain = [
            ("active", "=", True),
        ]

        if search:
            domain += [
                "|",
                ("name", "ilike", search),
                ("isbn", "ilike", search),
            ]

        pager = portal_pager(
            url="/my/library/books",
            total=Book.search_count(domain),
            page=page,
            step=12,
            url_args={"search":search}
        )

        books = Book.search(
            domain,
            order="name asc, id asc",
            limit=12,
            offset=pager["offset"]
        )

        values = self._prepare_portal_layout_values()

        values.update({
            "page_name": "library_books",
            "books": books,
            "search": search,
            "pager": pager
        })

        return request.render(
            "library_management_portal.portal_books",
            values,
        )