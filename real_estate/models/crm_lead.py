from odoo import fields, models, api
from odoo.exceptions import ValidationError, UserError



class CrmLead(models.Model):
  
    _inherit = 'crm.lead'
    _description = 'crm lead'

    agency = fields.Char(string="agency",
        help = 'the agency ')
    
    

    phone = fields.Char(required=True)
    phone_2 = fields.Char(required=True)

    def action_set_won_rainbowman(self):
        # self.set_revenue()
        self.check_revenue()
        print("hiii")
        self.won_message_to_print()
        return super (CrmLead, self).action_set_won_rainbowman()
        # raise ValidationError("you cant do it")

       
    
    def won_message_to_print(self):
        print("Lead" + self.name + "with number" + self.phone )

    # def set_revenue(self,amount=1000):
    #     self.expected_revenue = amount


    def check_revenue(self):
        if self.expected_revenue < 2000:
            raise ValidationError("the expected revenue must be > 2000")
        elif not self.email_from:
            raise ValidationError("Email is requeird")    
        
    def write (self, vals):
        res = super(CrmLead, self).write(vals)

        if 'email_from' in vals:
            print(self.email_from)

            
    # def unlink (self):
    #     for lead in self:
    #         # if 9 in lead.tag_ids.ids:
    #         if 9 in lead.partner_id.category_id.ids or not lead.partner_id:
    #             raise ValidationError("cant delete")
    #     return super (CrmLead,self).unlink        
 

        