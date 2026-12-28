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