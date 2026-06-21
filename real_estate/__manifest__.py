# -*- coding: utf-8 -*-
{
    'name': "Real estate",

    'summary': "real estate workflow update",

    'description': """
Long description of module's purpose
    """,

    'author': "Seif Khaled",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'crm', 'sale'],

    # always loaded
    'data': [
        'security/real_estate_security.xml',
        'security/ir.model.access.csv',
        'data/ir_sequence_data.xml',
        'data/mail_template_data.xml',
        'data/property_report_templates.xml',
        'data/lease_report.xml',
        'views/views.xml',
        'views/templates.xml',
        'views/property_views.xml',
        'views/crm_lead_views.xml',
        'views/sales_views.xml' ,
        'views/tenant_views.xml',
        'views/portal_templates.xml',
        'wizard/maintenance.xml',
        'wizard/payment.xml',
        'wizard/change_tenant.xml',
        'views/lease_views.xml',
        'views/menu.xml',
        'views/maintenance_request.xml',
        'views/lease_payment.xml',
        
        
        
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}

