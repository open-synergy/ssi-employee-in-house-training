import setuptools

with open('VERSION.txt', 'r') as f:
    version = f.read().strip()

setuptools.setup(
    name="odoo14-addons-open-synergy-ssi-employee-in-house-training",
    description="Meta package for open-synergy-ssi-employee-in-house-training Odoo addons",
    version=version,
    install_requires=[
        'odoo14-addon-ssi_employee_in_house_training',
        'odoo14-addon-ssi_employee_in_house_training_operating_unit',
    ],
    classifiers=[
        'Programming Language :: Python',
        'Framework :: Odoo',
        'Framework :: Odoo :: 14.0',
    ]
)
