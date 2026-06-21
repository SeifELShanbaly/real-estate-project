from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime, timedelta


class Lease(models.Model):
    _name = "real_estate.lease"
    _description = "Property Lease Agreement"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "start_date desc"

    # === CORE FIELDS ===
    name = fields.Char(
        string="Lease Reference", required=True, readonly=True, default="New"
    )

    # === RELATIONSHIPS (Many2one) ===
    property_id = fields.Many2one(
        "real_estate.property",
        string="Property",
        required=True,
        ondelete="cascade",  # If property deleted, delete lease too
        index=True,
        tracking=True,
    )
    tenant_id = fields.Many2one(
        "real_estate.tenant",
        string="Tenant",
        required=True,
        ondelete="cascade",
        index=True,
    )

    total_amount = fields.Float(
        string="Total Amount",
        compute="_compute_total_amount",
        store=True
    )
    # === LEASE TERMS ===
    start_date = fields.Date(string="Start Date", required=True)
    end_date = fields.Date(string="End Date", required=True)
    monthly_rent = fields.Float(string="Monthly Rent", required=True)
    deposit_paid = fields.Float(string="Deposit Paid")
    currency_id = fields.Many2one(
        "res.currency",
        string="Currency",
        default=lambda self: self.env.company.currency_id,
    )
    notes = fields.Text(string="Notes", compute="_change_note")
    tenant_info = fields.Text(string="Tenant INFO")
    duration_months = fields.Integer(
        string="Duration (Months)", compute="_compute_duration", store=True
    )
    is_active = fields.Boolean(string="Currently Active", compute="compute_is_active")
    user_id = fields.Text(string="Created By")
    last_reminder_sent = fields.Date(string="Last Reminder Sent", readonly=True)
    next_payment_date = fields.Date(string="Next Payment Date", readonly=True)
    maintenance_ids = fields.One2many("maintenance.request", "lease_id", string="Maintenance Requests")

    # === STATUS ===
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("active", "Active"),
            ("at_risk", "At Risk"),
            ("expired", "Expired"),
            ("cancelled", "Cancelled"),
        ],
        string="Status",
        default="draft",
        required=True,
    )

    @api.depends('monthly_rent', 'deposit_paid')
    def _compute_total_amount(self):
        for record in self:
            record.total_amount = (record.monthly_rent or 0.0) + (record.deposit_paid or 0.0)

    def make_active(self):
        for record in self:
            record.write({"state": "active"})

    def make_draft(self):
        for record in self:
            record.write({"state": "draft"})

    def make_at_risk(self):
        for record in self:
            record.write({"state": "at_risk"})

    def make_expired(self):
        if not self.env.user.has_group("real_estate.group_property_manager"):
            raise ValidationError("Only Property Managers can mark leases as expired.")
        for record in self:
            record.write({"state": "expired"})

    def update_property_price(self):
        for record in self:
            record.property_id.write({"price": self.monthly_rent})

    def maintenance_request(self):

        print("hello")

    # def write(self,vals_list):
    #    for record in self:
    #       if record.state not in ["draft"]:
    #          raise ValidationError("Cant realase active lease")

    def get_properties_data(self):
        for record in self:
            record.write({"notes": record.property_id.price})

    def get_property_data(self):
        for record in self:
            record.write(
                {
                    "notes": str(record.property_id.price)
                    + "-"
                    + record.tenant_id.name
                    + "-"
                    + str(record.tenant_id.phone)
                }
            )

    @api.depends("start_date", "end_date")
    def _compute_duration(self):
        for record in self:
            if record.start_date and record.end_date:
                delta = record.end_date - record.start_date
                record.duration_months = int(delta.days / 30)
            else:
                record.duration_months = 0

    @api.depends("start_date", "end_date", "state")
    def compute_is_active(self):
        today = fields.date.today()
        for record in self:
            if record.start_date and record.end_date:
                record.is_active = record.start_date <= today <= record.end_date
                record.write({"state": "active"})

            else:
                record.is_active = False

    @api.depends("start_date")
    def _change_note(self):
        today = fields.Date.today()

        for record in self:
            if record.start_date:
                change = record.start_date - today
                record.write({"notes": str(change.days)})
            else:
                record.notes = ""

    @api.onchange("property_id")
    def _onchange_property_id(self):
        if self.property_id and self.property_id.price:
            self.monthly_rent = self.property_id.price

    @api.onchange("tenant_id")
    def _onchange_property_id(self):
        if self.tenant_id and self.tenant_id.phone:
            self.tenant_info = self.tenant_id.phone

    @api.constrains("start_date", "end_date")
    def start_date_first(self):
        for record in self:
            if record.end_date < record.start_date:
                record.end_date = record.start_date + timedelta(days=1)

    @api.constrains("monthly_rent", "deposit_paid")
    def must_equal(self):
        for record in self:
            if record.monthly_rent == record.deposit_paid:
                raise ValidationError("deposit cant equal monthley rent")

    @api.onchange("property_id")
    def property_validation(self):
        for record in self:
            if record.property_id and record.property_id.available == False:
                raise ValidationError(
                    "The selected property is not available for lease."
                )

    # @api.constrains('property_id', 'start_date', 'end_date')
    # def _check_overlapping_leases(self):
    #     for lease in self:

    #         overlapping = self.search([
    #             ('property_id', '=', lease.property_id.id),
    #             ('id', '!=', lease.id),
    #             ('state', 'in', ['draft', 'active']),
    #             ('start_date', '<=', lease.end_date),
    #             ('end_date', '>=', lease.start_date),
    #         ])
    #         print("overlapping:", overlapping)
    #         if overlapping:
    #             raise ValidationError(
    #                 f"Property '{lease.property_id.name}' is already leased from "
    #                 f"{overlapping[0].start_date} to {overlapping[0].end_date}. "
    #                 f"id is: {overlapping[0].id}"
    #                 f"Cannot create overlapping lease."
    #                 )

    @api.constrains("tenant_id", "property_id")
    def _check_duplicate_lease(self):
        for rec in self:
            if rec.tenant_id and rec.property_id:
                overlapping = self.search(
                    [
                        ("id", "!=", rec.id),
                        ("tenant_id", "=", rec.tenant_id.id),
                        ("property_id", "=", rec.property_id.id),
                        # ('state', 'in', ['active', 'draft', 'at_risk']),
                    ],
                )

        if overlapping:
            raise ValidationError(
                f"This tenant already rented this property before.\n"
                f"Existing lease: {overlapping.start_date} → {overlapping.end_date}"
            )

    # @api.constrains('tenant_id')
    # def _check_tenant_phone(self):
    #     for rec in self:
    #         if rec.tenant_id and not rec.tenant_id.phone:
    #             raise ValidationError(
    #             f"Tenant '{rec.tenant_id.name}' must have a mobile number before creating a lease."
    #     )

    @api.constrains("property_id")
    def _check_crm_property_name(self):
        for rec in self:
            if rec.property_id:
                crm_lead = self.env["crm.lead"].search(
                    [("name", "=", rec.property_id.name)],
                )
        if crm_lead:
            raise ValidationError(
                f"CRM Lead '{crm_lead.name}' already exists with the same property name."
            )

    # @api.model
    # def create(self, vals):
    #     # """Override create to generate lease reference"""
    #     if vals.get('name', 'New') == 'New':
    #         vals['name'] = self.env['ir.sequence'].next_by_code('real_estate.lease') or 'New'
    #     return super(Lease, self).create(vals)

    # def create(self, vals):
    #     return super().create(vals)

    def send_reminder_email(self, reminder_type="upcoming"):
        """Send payment reminder based on type"""
        template_mapping = {
            "upcoming": "real_estate.email_template_payment_upcoming",
            "due_today": "real_estate.email_template_payment_due",
            "overdue_warning": "real_estate.email_template_payment_overdue",
        }

        template_xml_id = template_mapping.get(reminder_type)
        if not template_xml_id:
            return

        template = self.env.ref(template_xml_id, raise_if_not_found=False)
        if not template:
            return

        for lease in self:
            if not lease.tenant_id.email:
                lease.message_post(body="Could not send reminder: Tenant has no email.")
                continue
            # if not lease.next_payment_date:
            #     lease.message_post(body="Could not send reminder: No upcoming payment date found.")
            #     continue
            # Send the email
            template.send_mail(lease.id, force_send=True)

            # Log in chatter
            # reminder_label = reminder_type.replace('_', ' ').capitalize()
            # lease.message_post(body=f"Sent {reminder_label} reminder to {lease.tenant_id.email}")

            # Update last_reminder_sent field
            lease.last_reminder_sent = fields.Date.today()

    def send_reminder_email_due_today(self, reminder_type="due_today"):
        """Send payment reminder based on type"""
        template_mapping = {
            "upcoming": "real_estate.email_template_payment_upcoming",
            "due_today": "real_estate.email_template_payment_due",
            "overdue_warning": "real_estate.email_template_payment_overdue",
        }

        template_xml_id = template_mapping.get(reminder_type)
        if not template_xml_id:
            return

        template = self.env.ref(template_xml_id, raise_if_not_found=False)
        if not template:
            return

        for lease in self:
            if not lease.tenant_id.email:
                lease.message_post(body="Could not send reminder: Tenant has no email.")
                continue
        # if not lease.next_payment_date:
        #     lease.message_post(body="Could not send reminder: No upcoming payment date found.")
        #     continue
        # Send the email
        template.send_mail(lease.id, force_send=True)

        # Log in chatter
        # reminder_label = reminder_type.replace('_', ' ').capitalize()
        # lease.message_post(body=f"Sent {reminder_label} reminder to {lease.tenant_id.email}")

        # Update last_reminder_sent field
        lease.last_reminder_sent = fields.Date.today()

    def _cron_auto_expire_leases(self):
        """Scheduled action - expire leases whose end date has passed"""
        today = fields.Date.today()
        expired_leases = self.search(
            [
                ("end_date", "<", today),
            ]
        )
        for lease in expired_leases:
            lease.write({"state": "expired"})

    def _cron_auto_expire_leases(self):
        """Scheduled action - expire leases whose end date has passed"""
        today = fields.Date.today()
        expired_leases = self.search(
            [
                ("end_date", "<", today),
            ]
        )
        for lease in expired_leases:
            lease.write({"state": "expired"})
            lease.send_email_if_expired()

    def send_email_if_expired(self):

        template_xml_id = "real_estate.email_template_lease_expired"
        if not template_xml_id:
            return

        template = self.env.ref(template_xml_id, raise_if_not_found=False)
        if not template:
            return

        for lease in self:
            today = fields.Date.today()
            if not lease.tenant_id.email:
                lease.message_post(body="Could not send reminder: Tenant has no email.")
                continue

            if lease.end_date < today:
                template.send_mail(lease.id, force_send=True)
            else:
                continue
            
            
    def export_excel(self):
        return {
            'type': 'ir.actions.act_url',
            'url': f'/real_estate/lease/excel_export/{self.id}',
            'target': 'self',
        }

            # # Log in chatter
            # reminder_label = template_xml_id.replace('_', ' ').capitalize()
            # property.message_post(body=f"Sent {reminder_label} reminder to {property.tenant_id.email}")
            
    def action_print_lease_pdf(self):
        self.ensure_one()
        return self.env.ref('real_estate.action_lease_report').report_action(self)