# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class EmployeeInHouseTrainingEvaluationAnswer(models.Model):
    """Answer of one participant to one item of the evaluation.

    A participant has at most one answer for each item. Answers can only
    be written while the evaluation of the activity is open and the
    participant has not submitted it yet.
    """

    _name = "employee_in_house_training_evaluation_answer"
    _description = "Employee In-House Training Evaluation Answer"
    _order = "participant_id, item_id"

    participant_id = fields.Many2one(
        comodel_name="employee_in_house_training_participant",
        string="Participant",
        required=True,
        ondelete="cascade",
        help="Participant that gave the answer.",
    )
    item_id = fields.Many2one(
        comodel_name="employee_in_house_training_evaluation_item",
        string="Item",
        required=True,
        ondelete="restrict",
        help="Evaluation item that is answered.",
    )
    item_type = fields.Selection(
        related="item_id.item_type",
        string="Item Type",
        store=True,
        help="Type of the answered item.",
    )
    rating = fields.Integer(
        string="Rating",
        help="Rating from 1 to 5. Only used by rating items.",
    )
    text = fields.Text(
        string="Text",
        help="Free text. Only used by text items.",
    )

    @api.constrains("participant_id", "item_id")
    def _check_duplicate_answer(self):
        """Validate one answer per participant and item."""
        for record in self:
            criteria = [
                ("participant_id", "=", record.participant_id.id),
                ("item_id", "=", record.item_id.id),
                ("id", "!=", record.id),
            ]
            if self.search_count(criteria) > 0:
                error_message = _(
                    "Context: Validate evaluation answer\n"
                    "Database ID: %s\n"
                    "Problem: The item is already answered\n"
                    "Solution: Change the existing answer instead"
                ) % (record.id)
                raise ValidationError(error_message)

    @api.constrains("item_type", "rating")
    def _check_rating(self):
        """Validate that only rating items carry a rating from 1 to 5."""
        for record in self:
            if record.item_type == "rating":
                valid = 1 <= record.rating <= 5
            else:
                valid = not record.rating
            if not valid:
                error_message = _(
                    "Context: Validate evaluation answer\n"
                    "Database ID: %s\n"
                    "Problem: The rating is not valid for the item\n"
                    "Solution: Use a rating from 1 to 5 for a rating item "
                    "and no rating for a text item"
                ) % (record.id)
                raise ValidationError(error_message)

    def _check_writable(self):
        """Reject the change when the evaluation cannot receive answers.

        :raises UserError: when the evaluation is closed or submitted
        """
        for record in self:
            participant = record.participant_id.sudo()
            is_open = participant.training_id.evaluation_open
            if not is_open or participant.evaluation_submitted:
                error_message = _(
                    "Context: Change evaluation answer\n"
                    "Database ID: %s\n"
                    "Problem: The evaluation is closed or already submitted\n"
                    "Solution: Answers can only be changed while the "
                    "evaluation is open and not submitted"
                ) % (participant.id)
                raise UserError(error_message)

    @api.model_create_multi
    def create(self, vals_list):
        """Create answers while the evaluation accepts them.

        The check reads the created records, so a participant that
        comes from the context default is checked as well.

        :param vals_list: list of values of the new answers
        :return: the created answers
        """
        records = super().create(vals_list)
        records._check_writable()
        return records

    def write(self, vals):
        """Change answers while the evaluation accepts them.

        :param vals: values to write
        :return: result of the write
        """
        self._check_writable()
        result = super().write(vals)
        self._check_writable()
        return result
