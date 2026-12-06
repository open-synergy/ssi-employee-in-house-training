# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class EmployeeInHouseTrainingEvaluationSection(models.Model):
    """Master data of the sections of the training evaluation.

    A section groups the items of the evaluation, for example the
    trainer, the material or the facilities. The evaluation score is
    the average of the section averages.
    """

    _name = "employee_in_house_training_evaluation_section"
    _description = "Employee In-House Training Evaluation Section"
    _inherit = [
        "mixin.master_data",
    ]
    _order = "sequence, id"

    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Order of the section in the evaluation.",
    )
    item_ids = fields.One2many(
        comodel_name="employee_in_house_training_evaluation_item",
        inverse_name="section_id",
        string="Items",
        help="Items of the section.",
    )
