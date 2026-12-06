# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class EmployeeInHouseTrainingQuestion(models.Model):
    """Multiple choice question of the test bank of a training.

    One bank serves the pre-test and the post-test of the activity. The
    correct answer is only readable by the training groups, so a
    participant never receives the answer key. The bank is locked as
    soon as any participant has answered a question.
    """

    _name = "employee_in_house_training_question"
    _description = "Employee In-House Training Question"
    _order = "training_id, sequence, id"

    training_id = fields.Many2one(
        comodel_name="employee_in_house_training",
        string="Training",
        required=True,
        ondelete="cascade",
        help="Training activity that owns the question.",
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Order of the question in the test.",
    )
    question = fields.Text(
        string="Question",
        required=True,
        help="Text of the question.",
    )
    option_a = fields.Char(
        string="Option A",
        required=True,
        help="Text of the answer option A.",
    )
    option_b = fields.Char(
        string="Option B",
        required=True,
        help="Text of the answer option B.",
    )
    option_c = fields.Char(
        string="Option C",
        required=True,
        help="Text of the answer option C.",
    )
    option_d = fields.Char(
        string="Option D",
        required=True,
        help="Text of the answer option D.",
    )
    option_e = fields.Char(
        string="Option E",
        help="Text of the optional answer option E.",
    )
    correct_answer = fields.Selection(
        selection=[
            ("a", "A"),
            ("b", "B"),
            ("c", "C"),
            ("d", "D"),
            ("e", "E"),
        ],
        string="Correct Answer",
        required=True,
        groups="ssi_employee_in_house_training."
        "employee_in_house_training_viewer_group",
        help="Answer key of the question. Participants cannot read it.",
    )

    @api.constrains("correct_answer", "option_e")
    def _check_correct_answer_option(self):
        """Validate that the answer key E has an option E."""
        for record in self:
            if record.correct_answer == "e" and not record.option_e:
                error_message = _(
                    "Context: Validate question\n"
                    "Database ID: %s\n"
                    "Problem: The correct answer is E but option E is empty\n"
                    "Solution: Fill option E or choose another correct answer"
                ) % (record.id)
                raise ValidationError(error_message)

    def _raise_locked(self, trainings):
        """Reject the change when a training already has answers.

        :param trainings: ``employee_in_house_training`` recordset
        :raises UserError: when any of the trainings has an answer
        """
        for training in trainings:
            if training._has_answer():
                error_message = _(
                    "Context: Change question\n"
                    "Database ID: %s\n"
                    "Problem: The training already has answers\n"
                    "Solution: The question bank is locked, it cannot be "
                    "changed anymore"
                ) % (training.id)
                raise UserError(error_message)

    @api.model_create_multi
    def create(self, vals_list):
        """Create questions unless the training already has answers.

        :param vals_list: list of values of the new questions
        :return: the created questions
        """
        obj_training = self.env["employee_in_house_training"]
        trainings = obj_training
        for vals in vals_list:
            if vals.get("training_id"):
                trainings |= obj_training.browse(vals["training_id"])
        self._raise_locked(trainings)
        return super().create(vals_list)

    def write(self, vals):
        """Change questions unless the training already has answers.

        :param vals: values to write
        :return: result of the write
        """
        trainings = self.mapped("training_id")
        if vals.get("training_id"):
            trainings |= self.env["employee_in_house_training"].browse(
                vals["training_id"]
            )
        self._raise_locked(trainings)
        return super().write(vals)

    def unlink(self):
        """Delete questions unless the training already has answers.

        :return: result of the unlink
        """
        self._raise_locked(self.mapped("training_id"))
        return super().unlink()
