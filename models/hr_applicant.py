from odoo import api, fields, models
import logging

_logger = logging.getLogger(__name__)

class HrApplicant(models.Model):
    _inherit = 'hr.applicant'
    
    salary_base = fields.Monetary(
        string='Base Salary',
        currency_field='currency_id',
        tracking=True
    )
    indemnite = fields.Monetary(
        string='Allowances',
        currency_field='currency_id',
        tracking=True
    )
    marital = fields.Selection([
        ('single', 'Single'),
        ('married', 'Married')
    ], string='Family Situation', default='single')
    children = fields.Integer(string='Dependent Children', default=0)
    
    currency_id = fields.Many2one(
        'res.currency',
        related='company_id.currency_id',
        readonly=True
    )
    
    experience_years = fields.Float(
        string='Years of Experience',
        help="Total years of professional experience",
        related='candidate_id.experience_years',
        readonly=False,
        store=True,
        digits=(4, 1),
        tracking=True
    )
    birthdate = fields.Date(
        string='Date of Birth',
        related='candidate_id.birthdate',
        readonly=False,
        store=True,
        tracking=True
    )
    
    salary_brut = fields.Monetary(
        compute='_compute_salary',
        store=True,
        string='Gross Salary',
        currency_field='currency_id'
    )
    salary_net = fields.Monetary(
        compute='_compute_salary',
        store=True,
        string='Net Salary',
        currency_field='currency_id'
    )
    total_cost = fields.Monetary(
        compute='_compute_salary',
        store=True,
        string='Total Cost',
        currency_field='currency_id'
    )
    
    rule_line_ids = fields.One2many(
        'hr.applicant.salary.line',
        'applicant_id',
        string='Salary Rules Detail'
    )
    
    @api.depends('salary_base', 'indemnite', 'marital', 'children')
    def _compute_salary(self):
        _logger.info("========== _compute_salary TRIGGERED ==========")
        for rec in self:
            _logger.info(f"Computing for applicant ID={rec.id}, salary_base={rec.salary_base}")
            
            if not rec.salary_base:
                rec.salary_brut = rec.salary_net = rec.total_cost = 0
                rec.rule_line_ids.unlink()
                continue
            
            structure = self.env.ref(
                'odooextra_hr_mdck_mapayroll.hr_payroll_salary_structure_employe_mensuel',
                raise_if_not_found=False
            )
            
            if not structure:
                _logger.error("PAYROLL STRUCTURE NOT FOUND!")
                continue
            
            rules = structure.rule_ids.sorted('sequence')
            plafond = rec.company_id.plafond_secu or 6000.0
            
            localdict = {
                'contract': type('obj', (object,), {
                    'wage': rec.salary_base,
                    'employee_id': type('obj', (object,), {
                        'company_id': type('obj', (object,), {
                            'plafond_secu': plafond
                        })(),
                        'marital': rec.marital,
                        'children': rec.children,
                    })()
                })(),
                'employee': type('obj', (object,), {
                    'marital': rec.marital,
                    'children': rec.children,
                    'av_sal': 0,
                })(),
                'result': None,
                'min': min,
                'max': max,
            }
            
            category_totals = {
                'BASE': rec.salary_base,
                'INDM': rec.indemnite
            }
            rule_values = {}
            lines = []
            
            for rule in rules:
                try:
                    amount = 0
                    
                    localdict.update(category_totals)
                    localdict.update(rule_values)
                    
                    categories_obj = type('obj', (object,), category_totals)()
                    localdict['categories'] = categories_obj
                    
                    condition_ok = True
                    if rule.condition_select == 'python' and rule.condition_python:
                        try:
                            exec(rule.condition_python, localdict)
                            condition_ok = localdict.get('result', False)
                        except:
                            condition_ok = False
                    
                    if not condition_ok:
                        continue
                    
                    if rule.amount_select == 'fix':
                        amount = rule.amount_fix
                    elif rule.amount_select == 'percentage':
                        try:
                            base = eval(rule.amount_percentage_base, localdict)
                            amount = base * rule.amount_percentage / 100
                        except:
                            amount = 0
                    elif rule.amount_select == 'code':
                        try:
                            exec(rule.amount_python_compute, localdict)
                            amount = localdict.get('result', 0)
                        except:
                            amount = 0
                    
                    rule_values[rule.code] = amount
                    
                    cat_code = rule.category_id.code
                    if cat_code not in category_totals:
                        category_totals[cat_code] = 0
                    category_totals[cat_code] += amount
                    
                    if rule.appears_on_payslip:
                        lines.append((0, 0, {
                            'rule_id': rule.id,
                            'name': rule.name,
                            'code': rule.code,
                            'category_id': rule.category_id.id,
                            'amount': amount,
                        }))
                
                except Exception:
                    continue
            
            rec.rule_line_ids = lines
            rec.salary_brut = category_totals.get('BRUT', 0)
            rec.salary_net = category_totals.get('NET', 0)
            rec.total_cost = category_totals.get('TOTAL', 0)
            
            _logger.info(f"NET RESULT: BRUT={rec.salary_brut}, NET={rec.salary_net}, TOTAL={rec.total_cost}, RETENUES={category_totals.get('RETENUES', 0)}")
    
    @api.onchange('job_id')
    def _onchange_job_id(self):
        if self.job_id:
            if self.job_id.salary_base:
                self.salary_base = self.job_id.salary_base
            if self.job_id.total_indemnities:
                self.indemnite = self.job_id.total_indemnities
            if self.job_id.experience_years and not self.experience_years:
                self.experience_years = self.job_id.experience_years
    

    @api.onchange('salary_expected')
    def _onchange_salary_expected(self):
        _logger.info(f"salary_expected changed to: {self.salary_expected}")
        if self.salary_expected:
            self.salary_base = self.salary_expected
            _logger.info(f"Set salary_base to: {self.salary_base}")