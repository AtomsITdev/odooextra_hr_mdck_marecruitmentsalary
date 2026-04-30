from odoo import fields, models

class HrApplicantSalaryLine(models.Model):
    _name = 'hr.applicant.salary.line'
    _description = 'Ligne Salaire Candidat'
    _order = 'id'
    
    applicant_id = fields.Many2one(
        'hr.applicant',
        required=True,
        ondelete='cascade'
    )
    rule_id = fields.Many2one('hr.salary.rule', required=True)
    name = fields.Char(required=True)
    code = fields.Char(required=True)
    category_id = fields.Many2one('hr.salary.rule.category', required=True)
    amount = fields.Float()