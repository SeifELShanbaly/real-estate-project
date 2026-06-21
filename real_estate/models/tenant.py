from email.policy import default

from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime, timedelta
import re

class Tenant(models.Model):
    _name = 'real_estate.tenant'
    _description = 'Real Estate Tenant'
    _order = 'name asc'
    
    # === CORE FIELDS ===
    name = fields.Char(string='Tenant Name', required=True, index=True)
    email = fields.Char(string='Email', required=True, index=True)
    phone = fields.Char(string='Phone Number')
    mobile = fields.Char(string='Mobile Number')
    city = fields.Char(string='City')
    created_from_api = fields.Boolean(string="Created From API", readonly=True )
    user_id = fields.Many2one('res.users', string='Related User', index=True)
    property_type = fields.Selection(
        [
            ("apartment", "Apartment"),
            ("house", "House"),
            ("villa", "Villa"),
            ("commercial", "Commercial"),
        ],
        string='Property Type'
    )
    # === DATES ===
    date_joined = fields.Date(string='Date Joined', default=fields.Date.today, readonly=True)
    date_of_birth = fields.Date(string='Date of Birth')
    
    # === ADDITIONAL INFO ===
    notes = fields.Text(string='Notes')
    active = fields.Boolean(string='Active', default=True)
    lease_ids = fields.One2many('real_estate.lease','tenant_id', string='leases')
    
    
    # def write(self, vals):
    #     if not self.env.user.has_group('real_estate.tenant_manager'):
    #        raise ValidationError("Only Tenant Managers can control tenants")
       
    #     return super().write(vals)


    # def write(self, vals):
    #     if self.env.user.id != self.user_id.id:
    #        raise ValidationError("you must be the related user to edit this tenant")
    #     # vals['available'] = True
    #     return super().write(vals)
    
    
    def write(self, vals):
        is_manager = self.user_id.has_group('real_estate.tenant_manager')
        is_not_creator = self.env.user.id != self.user_id.id
        # if not is_manager and is_not_creator :
        #     raise ValidationError("The related user must be a Tenant Manager")

        return super().write(vals)
    
    
    def unlink(self):
        for rec in self:
            if rec.created_from_api and not self.env.user.has_group('real_estate.tenant_manager'):
                raise ValidationError(
                "Only Tenant Managers can delete tenants created from API."
            )
        return super().unlink()
    
   
    def copy(self, default=None):
        if not self.env.user.has_group('real_estate.tenant_manager'):
            raise ValidationError("Only Tenant Managers can duplicate tenants")

        return super().copy(default)