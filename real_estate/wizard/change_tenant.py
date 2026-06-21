from odoo import models, fields, api

class ChangeTenantWizard(models.TransientModel):
    _name = 'change.tenant.wizard'
    _description = 'Change Tenant Wizard'

    lease_id = fields.Many2one('real_estate.lease', string='Lease', required=True)
    tenant_id = fields.Many2one('real_estate.tenant', string='Tenant', store=True )

    def action_change_tenant(self):
            self.ensure_one()
            
            
            self.lease_id.write({
                'tenant_id': self.tenant_id.id,
            
            })