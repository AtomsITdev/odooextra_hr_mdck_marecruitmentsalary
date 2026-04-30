from odoo import fields, models


class HrCandidate(models.Model):
    _inherit = 'hr.candidate'
    
    experience_years = fields.Float(
        string='Years of Experience',
        help="Total years of professional experience",
        default=0.0,
        digits=(4, 1)
    )
    birthdate = fields.Date(
        string='Date of Birth'
    )
