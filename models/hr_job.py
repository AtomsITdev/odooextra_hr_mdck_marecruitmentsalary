# models/hr_job.py
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

class HrJob(models.Model):
    _inherit = 'hr.job'
    
    company_currency_id = fields.Many2one(
        'res.currency',
        related='company_id.currency_id',
        readonly=True
    )
    
    experience_years = fields.Float(
        string='Experience (years)',
        digits=(4, 1)
    )
    
    salary_base = fields.Monetary(
        string='Base Salary',
        currency_field='company_currency_id'
    )
    
    indemnity_ids = fields.One2many(
        'hr.job.indemnity',
        'job_id',
        string='Allowances'
    )
    
    total_indemnities = fields.Monetary(
        compute='_compute_salary_structure',
        string='Total Allowances',
        currency_field='company_currency_id',
        store=True
    )
    
    sum_per_individual = fields.Monetary(
        compute='_compute_salary_structure',
        string='Sum per Individual',
        currency_field='company_currency_id',
        store=True
    )
    
    sum_per_position = fields.Monetary(
        compute='_compute_salary_structure',
        string='Sum per Position',
        currency_field='company_currency_id',
        store=True
    )
    
    budget_per_position = fields.Monetary(
        string='Expected Salary',
        currency_field='company_currency_id'
    )
    
    total_budget = fields.Monetary(
        compute='_compute_salary_totals',
        currency_field='company_currency_id'
    )
    
    budget_variance = fields.Monetary(
        compute='_compute_salary_totals',
        currency_field='company_currency_id'
    )
    
    budget_status = fields.Selection([
        ('ok', 'Within budget'),
        ('warning', 'Exceeded'),
        ('no_budget', 'Undefined')
    ], compute='_compute_salary_totals')
    
    applicant_count_active = fields.Integer(compute='_compute_salary_totals')
    total_brut = fields.Monetary(compute='_compute_salary_totals', currency_field='company_currency_id')
    total_net = fields.Monetary(compute='_compute_salary_totals', currency_field='company_currency_id')
    total_cost = fields.Monetary(compute='_compute_salary_totals', currency_field='company_currency_id')
    average_salary = fields.Monetary(compute='_compute_salary_totals', currency_field='company_currency_id')
    
    @api.depends('salary_base', 'indemnity_ids.amount', 'no_of_recruitment')
    def _compute_salary_structure(self):
        for job in self:
            job.total_indemnities = sum(job.indemnity_ids.mapped('amount'))
            job.sum_per_individual = job.salary_base + job.total_indemnities
            job.sum_per_position = job.sum_per_individual * (job.no_of_recruitment or 1)
    
    @api.constrains('salary_base', 'indemnity_ids')
    def _check_indemnities_limit(self):
        for job in self:
            if job.salary_base and job.total_indemnities:
                max_indemnities = job.salary_base * 0.10
                if job.total_indemnities > max_indemnities:
                    raise ValidationError(
                        _('Total allowances (%.2f) cannot exceed 10%% of the base salary (%.2f).\n'
                          'Maximum allowed: %.2f') % (
                            job.total_indemnities,
                            job.salary_base,
                            max_indemnities
                        )
                    )
    
    @api.depends('application_ids.salary_brut', 
                 'application_ids.salary_net', 
                 'application_ids.total_cost',
                 'application_ids.stage_id.fold',
                 'application_ids.active',
                 'no_of_recruitment',
                 'budget_per_position')
    def _compute_salary_totals(self):
        for job in self:
            applicants = job.application_ids.filtered(
                lambda a: a.active and a.stage_id and not a.stage_id.fold and a.salary_brut > 0
            )
            
            count = len(applicants)
            job.applicant_count_active = count
            
            if count > 0:
                job.total_brut = sum(applicants.mapped('salary_brut'))
                job.total_net = sum(applicants.mapped('salary_net'))
                job.total_cost = sum(applicants.mapped('total_cost'))
                job.average_salary = job.total_brut / count
            else:
                job.total_brut = job.total_net = job.total_cost = job.average_salary = 0
            
            job.total_budget = job.budget_per_position * (job.no_of_recruitment or 1)
            job.budget_variance = job.total_budget - job.total_cost
            
            if not job.budget_per_position:
                job.budget_status = 'no_budget'
            elif job.total_cost > job.total_budget:
                job.budget_status = 'warning'
            else:
                job.budget_status = 'ok'
                
    def action_open_applicants_with_salary(self):
        return {
            'name': 'Active Candidates',
            'type': 'ir.actions.act_window',
            'res_model': 'hr.applicant',
            'view_mode': 'list,form',
            'domain': [
                ('job_id', '=', self.id),
                ('active', '=', True),
                ('stage_id.fold', '=', False),
                ('salary_brut', '>', 0)
            ],
            'context': {'default_job_id': self.id}
        }