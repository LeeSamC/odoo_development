from datetime import timedelta

from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError

class LibraryLoan(models.Model):
    _name = "library.loan"
    _description = "Library Loan"
    _order = "create_date desc"

    name = fields.Char(
        string="Reference",
        required=True,
        default="New",
        readonly=True,
        copy=False
    )

    book_id = fields.Many2one(
        "library.book",
        string="Book",
        required=True,
        onDelete="restrict"
    )

    member_id = fields.Many2one(
        "res.partner",
        string="Member",
        required=True,
        onDelete="restrict"
    )

    borrow_date = fields.Date(
        required=True,
        default=fields.Date.context_today
    )

    due_date = fields.Date(
        required=True,
        default=lambda self: (
            fields.Date.context_today(self)
            + timedelta(days=14)
        )
    )

    return_date = fields.Date(
        readonly=True
    )

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("borrowed", "Borrowed"),
            ("returned", "Returned")
        ],
        default="draft",
        required=True,
        copy=False
    )

    overdue_days = fields.Integer(
        compute="_compute_overdue_days"
    )

    _one_active_loan = models.UniqueIndex(
        "(book_id) WHERE state = 'borrowed'",
        "This book is already borrowed"
    )

    @api.depends("due_date", "state", "return_date")
    def _compute_overdue_days(self):
        today = fields.Date.context_today(self)

        for loan in self:
            if loan.state == "draft" or not loan.due_date:
                loan.overdue_days = 0

            else:
                end_date = loan.return_date or today

                loan.overdue_days = max(
                    (end_date - loan.due_date).days,
                    0
                )

    @api.onchange("borrow_date")
    def _onchange_borrow_date(self):
        if self.borrow_date:
            self.due_date = (self.borrow_date + timedelta(days=14))

    @api.constrains(
        "borrow_date",
        "due_date",
        "return_date"
    )
    def _check_dates(self):

        for loan in self:
            if loan.due_date < loan.borrow_date:
                raise ValidationError("Due date cannot be before borrow date")

            if (loan.return_date and loan.return_date < loan.borrow_date):
                raise ValidationError("Invalid return date")

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = (
                    self.env["ir.sequence"].next_by_code(
                        "library.loan"
                    ) or "New"
                )

            if vals.get("state", "draft") != "draft":
                raise UserError("New loans must start as draft")

            vals["state"] = "draft"
            vals["return_date"] = False

        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)

        if "return_date" in vals:
            raise UserError("Use the Return Book Action")

        protected_fields = {
            "book_id",
            "member_id",
            "borrow_date",
            "due_date"
        }

        for loan in self:
            if (loan.state != "draft" and protected_fields.intersection(vals)):
                raise UserError("Only draft loans can be edited")

            if "state" in vals:
                new_state = vals["state"]

                allowed_transitions = {
                    "draft" : ["borrowed"],
                    "borrowed" : ["returned"],
                    "returned" :[]
                }

                if new_state not in allowed_transitions[loan.state]:
                    raise UserError("Invalid loan status transition")

                if new_state == "borrowed":
                    book = self.env["library.book"].browse(
                        vals.get("book_id", loan.book_id.id)
                    )

                    if not book.available or not book.active:
                        raise UserError("This bookis not available")

        if vals.get("state") == "returned":
            vals["return_date"] = (
                fields.Date.context_today(self)
            )

        return super().write(vals)

    def action_borrow(self):
        self.ensure_one()

        self.write({
            "state" : "borrowed"
        })

    def action_return(self):
        self.ensure_one()

        self.write({
            "state" : "returned"
        })

    @api.ondelete(at_uninstall=False)
    def _unlink_except_draft(self):
        for loan in self:
            if loan.state != "draft":
                raise UserError("Only draft loans can be deleted")


    _inherit = [
        "mail.thread",
        "mail.activity.mixin"
    ]

    @api.model
    def _cron_remind_overdue_loans(self):
        today = fields.Date.context_today(self)

        overdue_loans = self.search([
            ("state", "=", "borrowed"),
            ("due_date", "<", today)
        ])

        for loan in overdue_loans:
            existing_reminders = loan.activity_ids.filtered(
                lambda activity:
                    activity.summary == "Overdue library loan"
            )

            if existing_reminders:
                continue

            assigned_user = loan.create_uid

            if not assigned_user.active or assigned_user.share:
                assigned_user = self.env.user

            loan.activity_schedule(
                "mail.mail_activity_data_todo",
                user_id = assigned_user.id,
                summary = "Overdue library loan",
                note = f"Please follow up on {loan.name}.",
                date_deadline = today
            )