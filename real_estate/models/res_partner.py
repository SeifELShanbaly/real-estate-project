
from odoo import fields, models


class ResPartner(models.Model):
  
    _inherit = 'res.partner'
    _description = 'Res Partner'

    agency = fields.Char(string="agency",
        help = 'the agency ')
    
    

    license_number = fields.Integer('license number')
    
    
    