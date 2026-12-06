# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class EmployeeInHouseTrainingEvaluationItem(models.Model):
    """Master data of the items of the training evaluation.

    The name of the item is the question that the participant answers.
    A rating item is answered with a value from 1 to 5, a text item is
    answered with free text. Every active item of an active section is
    part of the evaluation.
    """

    _name = "employee_in_house_training_evaluation_item"
    _description = "Employee In-House Training Evaluation Item"
    _inherit = [
        "mixin.master_data",
    ]
    _order = "section_id, sequence, id"

    section_id = fields.Many2one(
        comodel_name="employee_in_house_training_evaluation_section",
        string="Section",
        required=True,
        ondelete="restrict",
        help="Section of the evaluation that the item belongs to.",
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Order of the item inside its section.",
    )
    item_type = fields.Selection(
        selection=[
            ("rating", "Rating"),
            ("text", "Text"),
        ],
        string="Item Type",
        required=True,
        default="rating",
        help="A rating item is answered with 1 to 5, a text item with " "free text.",
    )
