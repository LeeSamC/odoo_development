from odoo import models, fields

class LibraryCategory(models.Model):
    _name = "library.category"
    _description = "Library Category"

    name = fields.Char(
        required = True
    )

    description = fields.Text()

    _unique_name = models.Constraint(
        "UNIQUE(name)",
        "A category with this name already exists"
    )