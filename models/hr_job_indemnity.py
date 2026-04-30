# models/hr_job_indemnity.py
from odoo import api, fields, models

class HrJobIndemnity(models.Model):
    _name = 'hr.job.indemnity'
    _description = 'Indemnité Poste'
    _order = 'sequence, id'
    
    job_id = fields.Many2one('hr.job', required=True, ondelete='cascade')
    indemnity_type_id = fields.Many2one('hr.indemnity.type', string='Type', required=True)
    amount = fields.Monetary(string='Montant', currency_field='currency_id')
    sequence = fields.Integer(related='indemnity_type_id.sequence', store=True)
    currency_id = fields.Many2one('res.currency', related='job_id.company_currency_id')