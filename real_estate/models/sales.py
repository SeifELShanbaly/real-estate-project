from odoo import models, fields


class SaleOrder(models.Model):
    _inherit = "sale.order"

    property_type = fields.Selection(
        [
            ("apartment", "Apartment"),
            ("house", "House"),
            ("villa", "Villa"),
            ("commercial", "Commercial"),
        ],
        string="Property Type",
        required=True,
    )

    def action_cancel(self):
        res = super().action_cancel()

        self.write({"property_type": "house"})

        return res
