from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError

class SaleOrder(models.Model):
    _inherit = "sale.order"

    requires_delivery_instructions = fields.Boolean(
        string="Requires Delivery Instructions"
    )

    delivery_instructions = fields.Text(
        string="Delivery Instructions"
    )

    def action_confirm(self):

        for order in self:
            if(order.requires_delivery_instructions and not (order.delivery_instructions or "").strip()):
                raise UserError(
                    "Please enter delivery instructions "
                    "before confirming this order"
                )

        return super().action_confirm()

    @api.constrains("state", "requires_delivery_instructions", "delivery_instructions")
    def _check_delivery_instructions(self):
        for order in self:
            if(order.state == "sale" and order.requires_delivery_instructions and not (order.delivery_instructions or "").strip()):
                raise ValidationError(
                    "Confirmed orders require delivery instructions"
                )