from odoo import models, fields, api
from odoo.exceptions import ValidationError, AccessError

class Property(models.Model):
    _name = 'real_estate.property'
    _description = 'Real Estate Property'
    _order = 'name asc'
    
    # === CORE FIELDS ===
    name = fields.Char(string='Property Name', required=True, index=True)
    description = fields.Text(string='Description')
    agent_id = fields.Many2one('res.users', string='Agent', default=lambda self: self.env.user, index=True)
    
    # === FINANCIAL FIELDS ===
    price = fields.Float(string='Monthly Rent', required=True)
    deposite_required = fields.Float (string='security deposit')
    available = fields.Boolean(string="Available", default=True, index=True)
    
    
    def write(self, vals):
        if not self.env.user.has_group('real_estate.group_property_manager'):
           raise ValidationError("Only Property Managers can control properties")
        vals['available'] = True
        return super().write(vals)
        
    
    def mark_as_available(self):
        for record in self:
            record.write({'available':True, 'price':0})

    def mark_as_unavailable(self):
        for record in self:
            record.write({'available':False})
            
    def basic_rent(self):
        for record in self:
            record.write({'price':3000})

    def add_price(self):
        for record in self:
            if record.available == True:
                return
            record.write({'price':record.price+1000})
    
    def get_available_properties(self):
        available_properties = self.env['crm.lead'].search([('partner_id.email','!=',False)])
        print(available_properties)
        # for rec in available_properties:
        self.write({'description':available_properties.mapped('name')})
        # for i in available_properties:
        
        
        
    lease_ids = fields.One2many('real_estate.lease','property_id', string='leases')
    
    
    
    _sql_constraints = [("name_uniq", "unique(name)", "Property should be unique")]
   