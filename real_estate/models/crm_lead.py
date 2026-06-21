from odoo import models, fields, api


class CrmLead(models.Model):
    _inherit = "crm.lead"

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
    
    
    created_tenant = fields.Boolean(string="Tenant Created", default=False)
    created_from_api = fields.Boolean(string="Created From API", readonly=True )

    def toggle_active(self):
        res = super(CrmLead, self).toggle_active()
        for rec in self:
            rec.write({"description": "restored"})
        return res

    def create_tenant(self):
        leads = self.search([
            ("email_from", "!=", False),
            ("property_type", "!=", False),
            ("created_tenant", "!=", True),
        ])

        for lead in leads:
            self.env["real_estate.tenant"].create(
                {
                    "name": lead.name,
                    "property_type": lead.property_type,
                    "email": lead.email_from ,
                }
            ) 
            lead.write({"created_tenant": True})
            
