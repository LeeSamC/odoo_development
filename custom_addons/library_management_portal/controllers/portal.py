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
            "/library/books",
            "/library/books/page/<int:page>",
        ],
        type="http",
        auth="public",
        website=True,
        methods=["GET"],
    )
    def library_books(self, page=1,search="", **kwargs):

        Book = request.env["library.book"].sudo()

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
            url="/library/books",
            total=Book.search_count(domain),
            page=page,
            step=12,
            url_args={"search":search}
        )

        records = Book.search(
            domain,
            order="name asc, id asc",
            limit=12,
            offset=pager["offset"]
        )

        books = [
            {
                "id": book.id,
                "name": book.name,
                "isbn": book.isbn,
                "description": book.description,
                "author": book.author_id.name,
                "available": book.available,
            }

            for book in records
        ]

        return request.render(
            "library_management_portal.portal_books",
            {
                "books": books,
                "search": search,
                "pager":pager,
                "is_guest": request.env.user._is_public(),
            }
        )

    @http.route(
        [
            "/my/library/loans",
            "/my/library/loans/page/<int:page>",
        ],
        type="http",
        auth="user",
        website=True,
        methods=["GET"],
    )
    def library_loans(self, page=1, **kwargs):
        self._check_library_access()

        Loan = request.env["library.loan"]

        domain = self._get_own_loan_domain()

        pager = portal_pager(
            url="/my/library/loans",
            total=Loan.search_count(domain),
            page=page,
            step=20
        )

        loans = Loan.search(
            domain,
            order="create_date desc, id desc",
            limit=20,
            offset=pager["offset"],
        )

        values = self._prepare_portal_layout_values()

        values.update({
            "page_name": "library_loans",
            "loans": loans,
            "pager": pager
        })

        return request.render(
            "library_management_portal.portal_loans",
            values
        )

    @http.route(
        "/my/library/loans/<int:loan_id>",
        type="http",
        auth="user",
        website=True,
        methods=["GET"],
    )
    def library_loan_detail(self, loan_id, **kwargs):
        self._check_library_access()

        domain = self._get_own_loan_domain()

        domain.append(
            ("id", "=", loan_id)
        )

        loan = request.env["library.loan"].search(
            domain,
            limit=1
        )

        if not loan:
            raise NotFound()

        values = self._prepare_portal_layout_values()

        values.update({
            "page_name": "library_loan_detail",
            "loan": loan
        })

        return request.render(
            "library_management_portal.portal_loan_detail",
            values,
        )

    @http.route(
        "/library/books/<int:book_id>/borrow",
        type="http",
        auth="user",
        website=True,
        methods=["GET", "POST"],
        csrf=True
    )
    def library_request_loan(self, book_id, **kwargs):
        self._check_library_access()

        book = request.env["library.book"].sudo().search(
            [
                ("id", "=", book_id),
                ("active", "=", True),
                ("available", "=", True),
            ],
            limit=1,
        )

        if not book:
            raise NotFound()

        if request.httprequest.method == "POST":
            member = request.env.user.partner_id

            Loan = request.env["library.loan"].sudo()

            existing = Loan.search(
                [
                    ("book_id", "=", book.id),
                    ("member_id", "=", member.id),
                    ("state", "in", ["draft", "borrowed"]),
                ],
                limit=1,
            )

            if not existing:
                Loan.create({
                    "book_id": book.id,
                    "member_id": member.id
                })

            return request.redirect("/my/library/loans")

        return request.render(
            "library_management_portal.portal_request_loan",
            {
                "book": {
                    "id": book.id,
                    "name": book.name
                }
            }
        )