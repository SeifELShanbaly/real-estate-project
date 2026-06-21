from odoo import models, fields, api
from odoo.exceptions import UserError , ValidationError
from datetime import timedelta

class PaymentRequestWizard(models.TransientModel):
    _name = 'payment.request.wizard'
    _description = 'payment Request Wizard'

    
    name = fields.Char(string='Payment Reference', required=True, copy=False, readonly=True, default='New')
   
    
    due_date = fields.Date(string='Due Date', required=True, tracking=True)
    amount = fields.Float(string='Amount Due', required=True, tracking=True)
    late_fee = fields.Float(string='Late Fee', tracking=True)
    late_fee_applied = fields.Boolean(string='Late Fee Applied', default=False)
    total_amount = fields.Float(string='Total Amount',compute='_compute_total_amount',store=True)
    created_by = fields.Many2one('res.users', string='Created By', default=lambda self: self.env.user)
    notes = fields.Text(string='Notes')
    
    payment_date = fields.Date(string='Payment Date', tracking=True)
    payment_method = fields.Selection([
        ('cash', 'Cash'),
        ('check', 'Check'),
        ('bank_transfer', 'Bank Transfer'),
        ('credit_card', 'Credit Card'),
        ('other', 'Other')
    ], string='Payment Method')
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('reconciled', 'Reconciled')
    ], default='draft', required=True, tracking=True)
    
    
    def action_submit_request(self):
       
        self.ensure_one()
        
        
            # 1. Create maintenance.request record
        self.env['lease.payment'].create({
            'name': self.name,
            'due_date': self.due_date,
            'amount': self.amount,
            'late_fee': self.late_fee,
            'late_fee_applied': self.late_fee_applied,
            'total_amount': self.total_amount,
            'created_by': self.created_by,
            'payment_date': self.payment_date,
            'payment_method': self.payment_method,
            'state': 'pending',
        })

    
   