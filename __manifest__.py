{
    'name': 'Modoock - Morocco Recruitment Salary Calculation',
    'version': '18.0.1.0.0',
    'category': 'Human Resources/Recruitment',
    'summary': 'Calculate applicant salaries using Moroccan payroll rules',
    'description': '''
Morocco Recruitment Salary Calculation
======================================
✓ Uses Moroccan payroll rules
✓ Automatic calculation: Gross, Net, Total Cost
✓ CNSS, AMO, IRPP calculated automatically
✓ Payroll mass by position
✓ Recruitment budget
✓ Detailed breakdown of employee and employer charges
✓ Management of allowances by position
    ''',
    'author': 'Modoock',
    'website': 'https://www.modoock.com',
    'depends': [
        'odooextra_hr_mdck_mapayroll',
        'hr_recruitment',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/hr_indemnity_type_views.xml',
        'views/hr_candidate_views.xml',
        'views/hr_job_views.xml',
        'views/hr_applicant_views.xml',
        'data/hr_indemnity_type_data.xml',
    ],
    'demo': [
        'demo/recruitment_demo.xml',
    ],
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
}