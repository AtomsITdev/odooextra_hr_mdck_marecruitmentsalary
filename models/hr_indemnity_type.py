# models/hr_indemnity_type.py
from odoo import fields, models

class HrIndemnityType(models.Model):
    _name = 'hr.indemnity.type'
    _description = 'Type d\'Indemnité'
    _order = 'sequence, name'
    
    name = fields.Char(string='Type', required=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)