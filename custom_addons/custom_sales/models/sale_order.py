from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError

class SaleOrder(models.Model):
    _inherit = "sale.order"

    priority = fields.Selection(
        selection=[
            ("0", "Normal"),
            ("1", "High"),
            ("2", "Urgent")
        ],
        string="Priority",
        default="0",
        required=True,
        tracking=True
    )

    client_order_ref = fields.Char(required=True)

    requires_delivery_instructions = fields.Boolean(
        string="Requires Delivery Instructions"
    )

    delivery_instructions = fields.Text(
        string="Delivery Instructions"
    )

    @api.constrains("client_order_ref")
    def _check_customer_reference(self):
        for order in self:
            if not (order.client_order_ref or "").strip():
                raise ValidationError(
                    ("Customer Reference cannot be empty or contain only spaces")
                )

    def action_confirm(self):

        minimum_total = 100.0

        for order in self:
            if(order.requires_delivery_instructions and not (order.delivery_instructions or "").strip()):
                raise UserError(
                    "Please enter delivery instructions "
                    "before confirming this order"
                )

            if not (order.client_order_ref or "").strip():
                raise UserError(
                    ("Enter a Customer Reference before confirming the order")
                )

            if order.currency_id.compare_amounts(order.amount_total, minimum_total) < 0:
                raise UserError(
                    (
                        "The order total must be at least %(minimum).2f "
                        "%(currency)s before confirmation"
                    )
                    % {
                        "minimum": minimum_total,
                        "currency": order.currency_id.name,
                    }
                )

        return super().action_confirm()

    @api.constrains("state", "requires_delivery_instructions", "delivery_instructions")
    def _check_delivery_instructions(self):
        for order in self:
            if(order.state == "sale" and order.requires_delivery_instructions and not (order.delivery_instructions or "").strip()):
                raise ValidationError(
                    "Confirmed orders require delivery instructions"
                )