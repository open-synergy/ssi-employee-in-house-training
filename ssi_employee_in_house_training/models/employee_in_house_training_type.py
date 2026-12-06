# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


class EmployeeInHouseTrainingType(models.Model):
    """Master data of in-house training types.

    A type classifies the training activities that the company
    organizes itself, for example development or coaching.
    """

    _name = "employee_in_house_training_type"
    _description = "Employee In-House Training Type"
    _inherit = [
        "mixin.master_data",
    ]
