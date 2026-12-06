# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class EmployeeInHouseTrainingAnswer(models.Model):
    """Answer of one participant to one question of a test.

    A participant has at most one answer for each question and test
    type. Answers can only be written while the test of that type is
    open and the participant has not submitted it yet.
    """

    _name = "employee_in_house_training_answer"
    _description = "Employee In-House Training Answer"
    _order = "participant_id, test_type, question_id"

    participant_id = fields.Many2one(
        comodel_name="employee_in_house_training_participant",
        string="Participant",
        required=True,
        ondelete="cascade",
        help="Participant that gave the answer.",
    )
    question_id = fields.Many2one(
        comodel_name="employee_in_house_training_question",
        string="Question",
        required=True,
        ondelete="cascade",
        help="Question that is answered.",
    )
    test_type = fields.Selection(
        selection=[
            ("pre", "Pre-Test"),
            ("post", "Post-Test"),
        ],
        string="Test Type",
        required=True,
        help="Test that the answer belongs to.",
    )
    answer = fields.Selection(
        selection=[
            ("a", "A"),
            ("b", "B"),
            ("c", "C"),
            ("d", "D"),
            ("e", "E"),
        ],
        string="Answer",
        required=True,
        help="Option that the participant chose.",
    )
    is_correct = fields.Boolean(
        string="Correct",
        compute="_compute_is_correct",
        compute_sudo=True,
        store=True,
        groups="ssi_employee_in_house_training."
        "employee_in_house_training_viewer_group",
        help="Checked when the answer equals the correct answer of the "
        "question. Participants cannot read it.",
    )

    @api.depends("answer", "question_id.correct_answer")
    def _compute_is_correct(self):
        """Compare the answer with the answer key of the question."""
        for record in self:
            result = bool(
                record.answer and record.answer == record.question_id.correct_answer
            )
            record.is_correct = result

    @api.constrains("participant_id", "question_id", "test_type")
    def _check_duplicate_answer(self):
        """Validate one answer per participant, question and test type."""
        for record in self:
            criteria = [
                ("participant_id", "=", record.participant_id.id),
                ("question_id", "=", record.question_id.id),
                ("test_type", "=", record.test_type),
                ("id", "!=", record.id),
            ]
            if self.search_count(criteria) > 0:
                error_message = _(
                    "Context: Validate answer\n"
                    "Database ID: %s\n"
                    "Problem: The question is already answered\n"
                    "Solution: Change the existing answer instead"
                ) % (record.id)
                raise ValidationError(error_message)

    @api.constrains("participant_id", "question_id")
    def _check_question_training(self):
        """Validate that the question belongs to the training."""
        for record in self:
            participant_training = record.participant_id.sudo().training_id
            question_training = record.question_id.sudo().training_id
            if participant_training != question_training:
                error_message = _(
                    "Context: Validate answer\n"
                    "Database ID: %s\n"
                    "Problem: The question belongs to another training\n"
                    "Solution: Answer a question of the training of the "
                    "participant"
                ) % (record.id)
                raise ValidationError(error_message)

    def _check_writable(self, participant, test_type):
        """Reject the change when the test cannot receive answers.

        :param participant: participant record of the answer
        :param test_type: ``pre`` or ``post``
        :raises UserError: when the test is closed or already submitted
        """
        if test_type not in ("pre", "post"):
            raise UserError(
                _(
                    "Context: Change answer\n"
                    "Database ID: %s\n"
                    "Problem: The test type is not valid\n"
                    "Solution: Use the pre-test or the post-test"
                )
                % (participant.id)
            )
        participant = participant.sudo()
        training = participant.training_id
        is_open = training["%s_test_open" % test_type]
        is_submitted = participant["%s_test_submitted" % test_type]
        if not is_open or is_submitted:
            error_message = _(
                "Context: Change answer\n"
                "Database ID: %s\n"
                "Problem: The test is closed or already submitted\n"
                "Solution: Answers can only be changed while the test is "
                "open and not submitted"
            ) % (participant.id)
            raise UserError(error_message)

    @api.model_create_multi
    def create(self, vals_list):
        """Create answers while the test accepts them.

        :param vals_list: list of values of the new answers
        :return: the created answers
        """
        obj_participant = self.env["employee_in_house_training_participant"]
        for vals in vals_list:
            self._check_writable(
                obj_participant.browse(vals.get("participant_id")),
                vals.get("test_type"),
            )
        return super().create(vals_list)

    def write(self, vals):
        """Change answers while the test accepts them.

        :param vals: values to write
        :return: result of the write
        """
        for record in self:
            self._check_writable(record.participant_id, record.test_type)
        return super().write(vals)
