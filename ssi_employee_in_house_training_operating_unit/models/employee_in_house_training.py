# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


class EmployeeInHouseTraining(models.Model):  # pylint: disable=too-few-public-methods
    # Adds operating_unit_id to the training activity. The detail
    # records (days, participants, attendance, questions, answers and
    # evaluation answers) are not given an operating unit: they follow
    # the activity they belong to, and no document is generated from it.
    _name = "employee_in_house_training"
    _inherit = [
        "employee_in_house_training",
        "mixin.single_operating_unit",
    ]
