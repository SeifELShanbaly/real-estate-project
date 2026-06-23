from odoo import models, fields, api
from odoo.addons.account.models.chart_template import template
from odoo.exceptions import ValidationError, AccessError


class Property(models.Model):
    _name = "real_estate.property"
    _description = "Real Estate Property"
    _order = "name asc"
    _inherit = ["mail.thread", "mail.activity.mixin"]

    # === CORE FIELDS ===
    name = fields.Char(string="Property Name", required=True, index=True)
    description = fields.Text(string="Description")
    bedrooms = fields.Integer(string="Number of Bedrooms")
    bathrooms = fields.Integer(string="Bathrooms")
    square_feet = fields.Float(string="Square Feet")
    agent_id = fields.Many2one(
        "res.users", string="Agent", default=lambda self: self.env.user, index=True
    )

    # === FINANCIAL FIELDS ===
    price = fields.Float(string="Monthly Rent", required=True)
    created_from_api = fields.Boolean(string="Created From API", readonly=True )
    crm_lead_id = fields.Many2one("crm.lead", string="Related CRM Lead", index=True)

    deposit_required = fields.Float(string="security deposit")
    available = fields.Boolean(string="Available", default=True, index=True)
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

    def write(self, vals):
        # if not self.env.user.has_group("real_estate.group_property_manager"):
        #     raise ValidationError("Only Property Managers can control properties")
        # vals["available"] = True
        return super().write(vals)

    def mark_as_available(self):
        for record in self:
            record.write({"available": True, "price": 0})

    def mark_as_unavailable(self):
        for record in self:
            record.write({"available": False})

    def basic_rent(self):
        for record in self:
            record.write({"price": 3000})

    def add_price(self):
        for record in self:
            if record.available == True:
                return
            record.write({"price": record.price + 1000})

    def get_available_properties(self):
        available_properties = self.env["crm.lead"].search(
            [("partner_id.email", "!=", False)]
        )
        print(available_properties)
        # for rec in available_properties:
        self.write({"description": available_properties.mapped("name")})
        # for i in available_properties:

    lease_ids = fields.One2many("real_estate.lease", "property_id", string="leases")

    _sql_constraints = [("name_uniq", "unique(name)", "Property should be unique")]

    def send_reminder_if_available(self):

        template = self.env.ref(
            "real_estate.email_template_property_available", raise_if_not_found=False
        )

        if not template:
            return

        for record in self:
            if record.available:
                template.send_mail(record.id, force_send=True)

    def action_export_excel(self):
        return {
            "type": "ir.actions.act_url",
            "url": f"/real_estate/property/excel_export/{self.id}",
            "target": "self",
        }

    def action_print_property_summary(self):
        self.ensure_one()
        return self.env.ref("real_estate.action_report_property_summary").report_action(
            self
        )
