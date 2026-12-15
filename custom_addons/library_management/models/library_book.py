from odoo import models, fields, api
from odoo.exceptions import ValidationError
import random

class LibraryBook(models.Model):
    _name = "library.book"
    _description = "Library Book"
    _order = "name asc"

    name = fields.Char(
        string="Book Title",
        required=True
    )

    isbn = fields.Char(
        string="ISBN",
        copy=False,
        index=True
    )

    description = fields.Text(
        string="Description"
    )

    price = fields.Float(
        string="Price",
        default=0.0
    )

    published_date = fields.Date(
        string="Published Date"
    )

    cover_image = fields.Image(
        string="Book Cover"
    )

    active = fields.Boolean(
        default=True
    )

    author_id = fields.Many2one(
        "library.author",
        string="Author",
        ondelete="restrict"
    )

    category_ids = fields.Many2many(
        "library.category",
        string="Categories"
    )

    discount = fields.Float(
        string="Discount (%)",
        default=0.0
    )

    final_price = fields.Float(
        string="Final Price",
        compute="_compute_final_price",
        store=True
    )

    loan_ids = fields.One2many(
        "library.loan",
        "book_id",
        string="Borrowing History"
    )

    available = fields.Boolean(
        compute="_compute_available",
        store=True,
        compute_sudo=True
    )

    @api.depends("price", "discount")
    def _compute_final_price(self):
        for book in self:
            book.final_price = (
                book.price - (book.price * book.discount / 100)
            )

    @api.constrains("price")
    def _check_price(self):
        for book in self:
            if book.price < 0:
                raise ValidationError("The book price cannot be negatice")

    @api.constrains("discount")
    def _check_discount(self):
        for book in self:
            if not 0 <= book.discount <= 100:
                raise ValidationError("Discount must be between 0 and 100")

    _unique_isbn = models.Constraint(
        "UNIQUE(isbn)",
        "A book with this ISBN already exist"
    )

    @api.onchange("price")
    def _onchange_price(self):
        if self.price > 500:
            return {
                "warning": {
                    "title": "Expensive book",
                    "message": (
                        "This book cost more than 500"
                        "Please verify the price"
                    )
                }
            }

    @api.depends("loan_ids.state")
    def _compute_available(self):
        for book in self:
            active_loans = book.loan_ids.filtered(
                lambda loan: loan.state == "borrowed"
            )

            book.available = not bool(active_loans)

    def _generate_unique_isbn(self):
        rng = random.SystemRandom()
        for _ in range(100):
            candidate = str(rng.randint(1000000000000, 9999999999999))
            if not self.search_count([("isbn", "=", candidate)]):
                return candidate
        raise ValueError("Could not generate a unique ISBN after 100 attempts.")


    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get("isbn") or vals.get("isbn") == "New":
                vals["isbn"] = self._generate_unique_isbn()
        return super().create(vals_list)
