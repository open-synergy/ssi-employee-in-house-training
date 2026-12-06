# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError


class EmployeeInHouseTrainingParticipant(models.Model):
    """Participant of an in-house training activity.

    Holds the attendance lines of the employee and the computed
    attendance percentage compared with the threshold of the activity.
    """

    _name = "employee_in_house_training_participant"
    _description = "Employee In-House Training Participant"
    _order = "training_id, id"

    training_id = fields.Many2one(
        comodel_name="employee_in_house_training",
        string="Training",
        required=True,
        ondelete="cascade",
        help="Training activity of the participant.",
    )
    employee_id = fields.Many2one(
        comodel_name="hr.employee",
        string="Employee",
        required=True,
        help="Employee that takes part in the training activity.",
    )
    user_id = fields.Many2one(
        comodel_name="res.users",
        string="User",
        related="employee_id.user_id",
        store=True,
        help="User of the employee. Used by the record rules.",
    )
    is_not_planned = fields.Boolean(
        string="Not Invited",
        readonly=True,
        help="Checked when the employee joined by scanning the QR code "
        "without being invited.",
    )
    attendance_ids = fields.One2many(
        comodel_name="employee_in_house_training_attendance",
        inverse_name="participant_id",
        string="Attendances",
        help="Attendance lines of the participant, one for each day.",
    )
    present_count = fields.Integer(
        string="Present Count",
        compute="_compute_attendance",
        store=True,
        help="Number of days the participant is present.",
    )
    attendance_rate = fields.Float(
        string="Attendance Rate (%)",
        compute="_compute_attendance",
        store=True,
        digits=(16, 2),
        help="Percentage of days the participant is present. Zero when "
        "the activity has no day yet.",
    )
    is_attendance_passed = fields.Boolean(
        string="Attendance Passed",
        compute="_compute_attendance",
        store=True,
        help="Checked when the attendance rate reaches the threshold of "
        "the activity.",
    )

    pre_test_open = fields.Boolean(
        string="Pre-Test Open",
        related="training_id.pre_test_open",
        help="Checked while the pre-test of the activity is open.",
    )
    post_test_open = fields.Boolean(
        string="Post-Test Open",
        related="training_id.post_test_open",
        help="Checked while the post-test of the activity is open.",
    )
    pre_test_score = fields.Float(
        string="Pre-Test Score",
        digits=(16, 2),
        readonly=True,
        copy=False,
        help="Score of the pre-test. Only meaningful once it is submitted.",
    )
    post_test_score = fields.Float(
        string="Post-Test Score",
        digits=(16, 2),
        readonly=True,
        copy=False,
        help="Score of the post-test. Only meaningful once it is submitted.",
    )
    pre_test_start_time = fields.Datetime(
        string="Pre-Test Start Time",
        readonly=True,
        copy=False,
        help="Time when the participant first opened the pre-test.",
    )
    post_test_start_time = fields.Datetime(
        string="Post-Test Start Time",
        readonly=True,
        copy=False,
        help="Time when the participant first opened the post-test.",
    )
    pre_test_end_time = fields.Datetime(
        string="Pre-Test End Time",
        readonly=True,
        copy=False,
        help="Time when the participant submitted the pre-test.",
    )
    post_test_end_time = fields.Datetime(
        string="Post-Test End Time",
        readonly=True,
        copy=False,
        help="Time when the participant submitted the post-test.",
    )
    pre_test_submitted = fields.Boolean(
        string="Pre-Test Submitted",
        readonly=True,
        copy=False,
        help="Checked when the participant submitted the pre-test.",
    )
    post_test_submitted = fields.Boolean(
        string="Post-Test Submitted",
        readonly=True,
        copy=False,
        help="Checked when the participant submitted the post-test.",
    )
    answer_ids = fields.One2many(
        comodel_name="employee_in_house_training_answer",
        inverse_name="participant_id",
        string="Answers",
        help="Answers of the participant to the pre-test and post-test.",
    )
    evaluation_open = fields.Boolean(
        string="Evaluation Open",
        related="training_id.evaluation_open",
        help="Checked while the evaluation of the activity is open.",
    )
    evaluation_answer_ids = fields.One2many(
        comodel_name="employee_in_house_training_evaluation_answer",
        inverse_name="participant_id",
        string="Evaluation Answers",
        help="Answers of the participant to the evaluation.",
    )
    evaluation_score = fields.Float(
        string="Evaluation Score",
        digits=(16, 2),
        readonly=True,
        copy=False,
        help="Score of the evaluation. Only meaningful once it is " "submitted.",
    )
    evaluation_start_time = fields.Datetime(
        string="Evaluation Start Time",
        readonly=True,
        copy=False,
        help="Time when the participant first opened the evaluation.",
    )
    evaluation_end_time = fields.Datetime(
        string="Evaluation End Time",
        readonly=True,
        copy=False,
        help="Time when the participant submitted the evaluation.",
    )
    evaluation_submitted = fields.Boolean(
        string="Evaluation Submitted",
        readonly=True,
        copy=False,
        help="Checked when the participant submitted the evaluation.",
    )

    @api.depends(
        "attendance_ids.is_present",
        "training_id.day_ids",
        "training_id.attendance_threshold",
    )
    def _compute_attendance(self):
        """Compute present days, rate and threshold result."""
        for record in self:
            day_count = len(record.training_id.day_ids)
            present = len(record.attendance_ids.filtered(lambda r: r.is_present))
            rate = 0.0
            if day_count:
                rate = present * 100.0 / day_count
            record.present_count = present
            record.attendance_rate = rate
            record.is_attendance_passed = bool(
                day_count and rate >= record.training_id.attendance_threshold
            )

    @api.constrains("employee_id", "training_id")
    def _check_duplicate_employee(self):
        """Validate one participant line per employee."""
        for record in self:
            criteria = [
                ("training_id", "=", record.training_id.id),
                ("employee_id", "=", record.employee_id.id),
                ("id", "!=", record.id),
            ]
            if self.search_count(criteria) > 0:
                error_message = _(
                    "Context: Validate participant\n"
                    "Database ID: %s\n"
                    "Problem: Employee is already a participant\n"
                    "Solution: Remove the duplicated participant"
                ) % (record.id)
                raise ValidationError(error_message)

    @api.model_create_multi
    def create(self, vals_list):
        """Create participants and their attendance lines.

        :param vals_list: list of values of the new participants
        :return: the created participants
        """
        records = super().create(vals_list)
        records._sync_attendances()
        return records

    def _sync_attendances(self):
        """Create the missing attendance lines of the participants.

        One line is created for every day of the activity that the
        participant does not have a line for yet.
        """
        obj_attendance = self.env["employee_in_house_training_attendance"].sudo()
        for record in self:
            existing = record.attendance_ids.mapped("day_id")
            for day in record.training_id.day_ids - existing:
                obj_attendance.create({"participant_id": record.id, "day_id": day.id})

    def _get_test_questions(self):
        """Return the questions of the activity, without the answer key.

        :return: ``employee_in_house_training_question`` recordset in
            the order of the test, read with elevated rights
        """
        self.ensure_one()
        return self.training_id.sudo().question_ids

    def _check_test_type(self, test_type):
        """Validate the test type argument.

        :param test_type: ``pre`` or ``post``
        :raises UserError: when the type is unknown
        """
        self.ensure_one()
        if test_type not in ("pre", "post"):
            raise UserError(
                _(
                    "Context: Take test\n"
                    "Database ID: %s\n"
                    "Problem: The test type is not valid\n"
                    "Solution: Use the pre-test or the post-test"
                )
                % (self.id)
            )

    def _check_test_owner(self):
        """Validate that the current user is the participant.

        :raises AccessError: when the participant is another user
        """
        self.ensure_one()
        if self.sudo().user_id != self.env.user:
            raise AccessError(
                _(
                    "Context: Take test\n"
                    "Database ID: %s\n"
                    "Problem: The test belongs to another participant\n"
                    "Solution: Take only your own test"
                )
                % (self.id)
            )

    def _check_test_available(self, test_type):
        """Validate that the participant can answer the test now.

        The current user must be the participant, the test must be
        open and it must not be submitted yet.

        :param test_type: ``pre`` or ``post``
        :raises UserError: when the test is closed or submitted
        """
        self.ensure_one()
        self._check_test_type(test_type)
        self._check_test_owner()
        participant = self.sudo()
        is_open = participant.training_id["%s_test_open" % test_type]
        if not is_open or participant["%s_test_submitted" % test_type]:
            raise UserError(
                _(
                    "Context: Take test\n"
                    "Database ID: %s\n"
                    "Problem: The test is closed or already submitted\n"
                    "Solution: Take the test only while it is open, once"
                )
                % (self.id)
            )

    def _action_start_test(self, test_type):
        """Return the client action of the test page.

        :param test_type: ``pre`` or ``post``
        :return: ``ir.actions.client`` that opens the test page
        """
        self.ensure_one()
        self._check_test_available(test_type)
        name = _("Pre-Test") if test_type == "pre" else _("Post-Test")
        return {
            "type": "ir.actions.client",
            "tag": "ssi_employee_in_house_training.test_page",
            "name": name,
            "params": {"participant_id": self.id, "test_type": test_type},
        }

    def action_start_pre_test(self):
        """Open the test page of the pre-test.

        :return: ``ir.actions.client`` that opens the test page
        """
        self.ensure_one()
        return self._action_start_test("pre")

    def action_start_post_test(self):
        """Open the test page of the post-test.

        :return: ``ir.actions.client`` that opens the test page
        """
        self.ensure_one()
        return self._action_start_test("post")

    def get_test_data(self, test_type):
        """Return the questions and saved answers of a test.

        The start time is filled on the first call. A submitted test is
        returned too, so the page can show it in read mode. The answer
        key is never part of the result.

        :param test_type: ``pre`` or ``post``
        :return: dict with ``title``, ``submitted``, ``score``,
            ``questions`` and ``answers`` (question id to chosen option)
        """
        self.ensure_one()
        self._check_test_type(test_type)
        self._check_test_owner()
        participant = self.sudo()
        submitted = participant["%s_test_submitted" % test_type]
        if not submitted:
            self._check_test_available(test_type)
            start_field = "%s_test_start_time" % test_type
            if not participant[start_field]:
                participant.write({start_field: fields.Datetime.now()})
        questions = []
        for question in self._get_test_questions():
            options = [
                {"key": "a", "label": question.option_a},
                {"key": "b", "label": question.option_b},
                {"key": "c", "label": question.option_c},
                {"key": "d", "label": question.option_d},
            ]
            if question.option_e:
                options.append({"key": "e", "label": question.option_e})
            questions.append(
                {
                    "id": question.id,
                    "question": question.question,
                    "options": options,
                }
            )
        obj_answer = self.env["employee_in_house_training_answer"].sudo()
        saved = obj_answer.search(
            [("participant_id", "=", self.id), ("test_type", "=", test_type)]
        )
        answers = {answer.question_id.id: answer.answer for answer in saved}
        return {
            "title": participant.training_id.name,
            "submitted": submitted,
            "score": participant["%s_test_score" % test_type] if submitted else 0.0,
            "questions": questions,
            "answers": answers,
        }

    def save_answer(self, test_type, question_id, answer):
        """Save the answer of one question, replacing a previous one.

        :param test_type: ``pre`` or ``post``
        :param question_id: id of the answered question
        :param answer: chosen option, ``a`` to ``e``
        :return: True when the answer is saved
        """
        self.ensure_one()
        self._check_test_available(test_type)
        question = self._get_test_questions().filtered(lambda r: r.id == question_id)
        valid = bool(question) and (
            answer in ("a", "b", "c", "d") or (answer == "e" and question.option_e)
        )
        if not valid:
            raise UserError(
                _(
                    "Context: Save answer\n"
                    "Database ID: %s\n"
                    "Problem: The question or the option is not valid\n"
                    "Solution: Choose an option of a question of this test"
                )
                % (self.id)
            )
        existing = self.env["employee_in_house_training_answer"].search(
            [
                ("participant_id", "=", self.id),
                ("test_type", "=", test_type),
                ("question_id", "=", question.id),
            ]
        )
        if existing:
            existing.write({"answer": answer})
        else:
            self.env["employee_in_house_training_answer"].create(
                {
                    "participant_id": self.id,
                    "question_id": question.id,
                    "test_type": test_type,
                    "answer": answer,
                }
            )
        return True

    def submit_test(self, test_type):
        """Submit the test and compute its score.

        The score is the number of correct answers times 5 divided by
        the number of questions. A question without answer counts as
        wrong. A score of zero or less becomes 1, and the score is not
        rounded to a whole number.

        :param test_type: ``pre`` or ``post``
        :return: the score of the test
        """
        self.ensure_one()
        self._check_test_available(test_type)
        participant = self.sudo()
        question_count = len(self._get_test_questions())
        correct = (
            self.env["employee_in_house_training_answer"]
            .sudo()
            .search_count(
                [
                    ("participant_id", "=", self.id),
                    ("test_type", "=", test_type),
                    ("is_correct", "=", True),
                ]
            )
        )
        result = 0.0
        if question_count:
            result = correct * 5.0 / question_count
        if result <= 0:
            result = 1.0
        participant.write(
            {
                "%s_test_score" % test_type: result,
                "%s_test_end_time" % test_type: fields.Datetime.now(),
                "%s_test_submitted" % test_type: True,
            }
        )
        return result

    def _check_evaluation_available(self):
        """Validate that the participant can fill the evaluation now.

        The current user must be the participant, the evaluation must
        be open and it must not be submitted yet.

        :raises AccessError: when the participant is another user
        :raises UserError: when the evaluation is closed or submitted
        """
        self.ensure_one()
        self._check_test_owner()
        participant = self.sudo()
        if not participant.training_id.evaluation_open or (
            participant.evaluation_submitted
        ):
            raise UserError(
                _(
                    "Context: Fill evaluation\n"
                    "Database ID: %s\n"
                    "Problem: The evaluation is closed or already submitted\n"
                    "Solution: Fill the evaluation only while it is open, "
                    "once"
                )
                % (self.id)
            )

    def _get_evaluation_items(self):
        """Return the items that are part of the evaluation.

        :return: active items of active sections, in the order of the
            sections and of the items, read with elevated rights
        """
        self.ensure_one()
        obj_item = self.env["employee_in_house_training_evaluation_item"].sudo()
        items = obj_item.search([("section_id.active", "=", True)])
        return items.sorted(
            lambda r: (r.section_id.sequence, r.section_id.id, r.sequence, r.id)
        )

    def action_start_evaluation(self):
        """Open the evaluation page of the participant.

        :return: ``ir.actions.client`` that opens the evaluation page
        """
        self.ensure_one()
        self._check_evaluation_available()
        return {
            "type": "ir.actions.client",
            "tag": "ssi_employee_in_house_training.evaluation_page",
            "name": _("Evaluation"),
            "params": {"participant_id": self.id},
        }

    def get_evaluation_data(self):
        """Return the sections, items and saved answers of the evaluation.

        The start time is filled on the first call. A submitted
        evaluation is returned too, so the page can show it in read mode.

        :return: dict with ``title``, ``submitted``, ``score`` and
            ``sections`` (each with its ``trainers`` and ``items``)
        """
        self.ensure_one()
        self._check_test_owner()
        participant = self.sudo()
        submitted = participant.evaluation_submitted
        if not submitted:
            self._check_evaluation_available()
            if not participant.evaluation_start_time:
                participant.write({"evaluation_start_time": fields.Datetime.now()})
        saved = {
            answer.item_id.id: answer for answer in participant.evaluation_answer_ids
        }
        training = participant.training_id
        trainer_section = self.env.ref(
            "ssi_employee_in_house_training."
            "employee_in_house_training_evaluation_section_trainer",
            raise_if_not_found=False,
        )
        sections = []
        for item in self._get_evaluation_items():
            if not sections or sections[-1]["id"] != item.section_id.id:
                is_trainer = trainer_section and item.section_id == trainer_section
                trainers = training.trainer_partner_ids.mapped("name")
                sections.append(
                    {
                        "id": item.section_id.id,
                        "name": item.section_id.name,
                        "trainers": trainers if is_trainer else [],
                        "items": [],
                    }
                )
            answer = saved.get(item.id)
            sections[-1]["items"].append(
                {
                    "id": item.id,
                    "name": item.name,
                    "item_type": item.item_type,
                    "rating": answer.rating if answer else 0,
                    "text": (answer.text or "") if answer else "",
                }
            )
        return {
            "title": training.name,
            "submitted": submitted,
            "score": participant.evaluation_score if submitted else 0.0,
            "sections": sections,
        }

    def save_evaluation_answer(self, item_id, rating, text):
        """Save the answer of one item, replacing a previous one.

        :param item_id: id of the answered item
        :param rating: rating from 1 to 5, used by rating items
        :param text: free text, used by text items
        :return: True when the answer is saved
        :raises UserError: when the item is not part of the evaluation
        """
        self.ensure_one()
        self._check_evaluation_available()
        item = self._get_evaluation_items().filtered(lambda r: r.id == item_id)
        if not item:
            raise UserError(
                _(
                    "Context: Save evaluation answer\n"
                    "Database ID: %s\n"
                    "Problem: The item is not part of the evaluation\n"
                    "Solution: Answer an item that is shown on the page"
                )
                % (self.id)
            )
        values = {"rating": 0, "text": False}
        if item.item_type == "rating":
            values["rating"] = rating
        else:
            values["text"] = text
        obj_answer = self.env["employee_in_house_training_evaluation_answer"].sudo()
        existing = obj_answer.search(
            [("participant_id", "=", self.id), ("item_id", "=", item.id)]
        )
        if existing:
            existing.write(values)
        else:
            values.update({"participant_id": self.id, "item_id": item.id})
            obj_answer.create(values)
        return True

    def _compute_evaluation_score(self, items, answers):
        """Compute the evaluation score of the participant.

        The score is the average of the section averages. Only the
        sections with at least one rating item are counted.

        :param items: evaluation items of the evaluation
        :param answers: dict of item id to answer record
        :return: the evaluation score
        """
        self.ensure_one()
        averages = []
        for section in items.mapped("section_id"):
            ratings = [
                answers[item.id].rating
                for item in items
                if item.section_id == section and item.item_type == "rating"
            ]
            if ratings:
                averages.append(sum(ratings) / len(ratings))
        result = 0.0
        if averages:
            result = sum(averages) / len(averages)
        return result

    def submit_evaluation(self):
        """Submit the evaluation and compute its score.

        Every item of the evaluation must be answered. The score is the
        average of the average rating of each section.

        :return: the score of the evaluation
        :raises UserError: when an item is not answered yet
        """
        self.ensure_one()
        self._check_evaluation_available()
        participant = self.sudo()
        items = self._get_evaluation_items()
        answers = {
            answer.item_id.id: answer for answer in participant.evaluation_answer_ids
        }
        for item in items:
            answer = answers.get(item.id)
            filled = bool(answer) and (
                answer.rating if item.item_type == "rating" else answer.text
            )
            if not filled:
                raise UserError(
                    _(
                        "Context: Submit evaluation\n"
                        "Database ID: %s\n"
                        "Problem: The evaluation has an unanswered item\n"
                        "Solution: Answer every item before submitting"
                    )
                    % (self.id)
                )
        result = self._compute_evaluation_score(items, answers)
        participant.write(
            {
                "evaluation_score": result,
                "evaluation_end_time": fields.Datetime.now(),
                "evaluation_submitted": True,
            }
        )
        return result
