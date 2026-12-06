# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

from odoo.addons.ssi_decorator import ssi_decorator


class EmployeeInHouseTraining(models.Model):
    """Training activity organized by the company for its employees.

    The activity runs through confirm, approval, open and done states.
    Confirming it generates one training day for each date of its
    period, and one attendance line for each participant and day.
    """

    _name = "employee_in_house_training"
    _description = "Employee In-House Training"
    _inherit = [
        "mixin.transaction_confirm",
        "mixin.transaction_open",
        "mixin.transaction_done",
        "mixin.transaction_cancel",
        "mixin.transaction_terminate",
        "mixin.transaction_date_duration",
    ]

    # mixin.multiple_approval attributes
    _approval_from_state = "draft"
    _approval_to_state = "open"
    _approval_state = "confirm"
    _after_approved_method = "action_open"

    # Attributes related to add element on view automatically
    _automatically_insert_view_element = True
    _automatically_insert_open_button = False
    _automatically_insert_open_policy_fields = False

    # Attributes related to add element on form view automatically
    _statusbar_visible_label = "draft,confirm,open,done"
    _policy_field_order = [
        "confirm_ok",
        "open_ok",
        "approve_ok",
        "reject_ok",
        "restart_approval_ok",
        "done_ok",
        "cancel_ok",
        "terminate_ok",
        "restart_ok",
        "manual_number_ok",
    ]
    _header_button_order = [
        "action_confirm",
        "action_approve",
        "action_reject",
        "action_done",
        "%(ssi_transaction_cancel_mixin.base_select_cancel_reason_action)d",
        "%(ssi_transaction_terminate_mixin.base_select_terminate_reason_action)d",
        "action_restart",
        "action_recompute_all_fields",
    ]

    # Attributes related to add element on search view automatically
    _state_filter_order = [
        "dom_draft",
        "dom_confirm",
        "dom_open",
        "dom_done",
        "dom_cancel",
        "dom_terminate",
        "dom_reject",
    ]

    # Sequence attribute
    _create_sequence_state = "open"

    # E.11: insert form elements into view
    @ssi_decorator.insert_on_form_view()
    def _insert_form_element(self, view_arch):
        if self._automatically_insert_view_element:
            view_arch = self._reconfigure_statusbar_visible(view_arch)
        return view_arch

    # E.12: provide additional policy fields
    @api.model
    def _get_policy_field(self):
        res = super()._get_policy_field()
        policy_field = [
            "confirm_ok",
            "approve_ok",
            "reject_ok",
            "open_ok",
            "done_ok",
            "cancel_ok",
            "terminate_ok",
            "restart_ok",
            "manual_number_ok",
            "restart_approval_ok",
        ]
        res += policy_field
        return res

    type_id = fields.Many2one(
        comodel_name="employee_in_house_training_type",
        string="Type",
        required=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Type of the in-house training activity.",
    )
    location = fields.Char(
        string="Location",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Place where the training activity takes place.",
    )
    trainer_partner_ids = fields.Many2many(
        comodel_name="res.partner",
        relation="employee_in_house_training_trainer_rel",
        column1="training_id",
        column2="partner_id",
        string="Trainers",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Trainers of the activity. An internal trainer is selected "
        "through the contact of the employee.",
    )
    material = fields.Binary(
        string="Material",
        attachment=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Training material file.",
    )
    material_name = fields.Char(
        string="Material File Name",
        help="File name of the training material.",
    )
    material_url = fields.Char(
        string="Material URL",
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Link to the training material hosted elsewhere.",
    )
    attendance_threshold = fields.Float(
        string="Attendance Threshold (%)",
        default=70.0,
        required=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Minimum attendance percentage that a participant must "
        "reach to pass the attendance requirement. Between 0 and 100.",
    )
    day_ids = fields.One2many(
        comodel_name="employee_in_house_training_day",
        inverse_name="training_id",
        string="Days",
        readonly=True,
        help="Training days generated from the period of the activity.",
    )
    participant_ids = fields.One2many(
        comodel_name="employee_in_house_training_participant",
        inverse_name="training_id",
        string="Participants",
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "open": [("readonly", False)],
        },
        help="Employees that take part in the training activity.",
    )
    participant_count = fields.Integer(
        string="Participant Count",
        compute="_compute_participant_count",
        help="Number of participants of the activity.",
    )
    day_count = fields.Integer(
        string="Day Count",
        compute="_compute_day_count",
        help="Number of training days of the activity.",
    )
    question_ids = fields.One2many(
        comodel_name="employee_in_house_training_question",
        inverse_name="training_id",
        string="Questions",
        readonly=True,
        states={
            "draft": [("readonly", False)],
            "open": [("readonly", False)],
        },
        help="Question bank used by the pre-test and the post-test.",
    )
    question_count = fields.Integer(
        string="Question Count",
        compute="_compute_question_count",
        help="Number of questions in the question bank.",
    )
    pre_test_open = fields.Boolean(
        string="Pre-Test Open",
        readonly=True,
        copy=False,
        help="Checked while participants can take the pre-test.",
    )
    post_test_open = fields.Boolean(
        string="Post-Test Open",
        readonly=True,
        copy=False,
        help="Checked while participants can take the post-test.",
    )

    @api.depends("participant_ids")
    def _compute_participant_count(self):
        """Count the participants of the activity."""
        for record in self:
            result = len(record.participant_ids)
            record.participant_count = result

    @api.depends("day_ids")
    def _compute_day_count(self):
        """Count the training days of the activity."""
        for record in self:
            result = len(record.day_ids)
            record.day_count = result

    @api.depends("question_ids")
    def _compute_question_count(self):
        """Count the questions of the question bank."""
        for record in self:
            result = len(record.question_ids)
            record.question_count = result

    @api.constrains("pre_test_open", "post_test_open")
    def _check_test_open(self):
        """Validate that a test is only open on a running activity.

        A test can be open only while the activity is on progress and
        the question bank has at least one question.
        """
        for record in self:
            is_open = record.pre_test_open or record.post_test_open
            if is_open and (record.state != "open" or not record.question_ids):
                error_message = _(
                    "Context: Open test\n"
                    "Database ID: %s\n"
                    "Problem: The activity is not on progress or has no "
                    "question\n"
                    "Solution: Add questions and open the test while the "
                    "activity is on progress"
                ) % (record.id)
                raise ValidationError(error_message)

    @api.constrains("attendance_threshold")
    def _check_attendance_threshold(self):
        """Validate that the threshold is between 0 and 100."""
        for record in self:
            if record.attendance_threshold < 0 or record.attendance_threshold > 100:
                error_message = _(
                    "Context: Validate attendance threshold\n"
                    "Database ID: %s\n"
                    "Problem: Attendance threshold out of range\n"
                    "Solution: Set a value between 0 and 100"
                ) % (record.id)
                raise ValidationError(error_message)

    @ssi_decorator.post_confirm_action()
    def _01_generate_days_and_attendances(self):
        """Align training days and attendance lines after confirm.

        The action is idempotent: dates that already have a day are
        kept, days outside of the period are removed, and attendance
        lines are only created when they are missing.
        """
        self.ensure_one()
        self._sync_days()

    def _get_period_dates(self):
        """Return the list of dates covered by the activity period.

        :return: dates from the start date up to the end date
        """
        self.ensure_one()
        result = []
        if self.date_start and self.date_end:
            current = self.date_start
            while current <= self.date_end:
                result.append(current)
                current = fields.Date.add(current, days=1)
        return result

    def _sync_days(self):
        """Synchronize training days with the period of the activity.

        Missing dates get a new day, days that fall outside of the
        period are removed. Then every participant gets an attendance
        line for every day.
        """
        self.ensure_one()
        obj_day = self.env["employee_in_house_training_day"]
        dates = self._get_period_dates()
        existing = {day.date: day for day in self.day_ids}
        for date in dates:
            if date not in existing:
                obj_day.create({"training_id": self.id, "date": date})
        outdated = self.day_ids.filtered(lambda r: r.date not in dates)
        outdated.unlink()
        self.participant_ids._sync_attendances()

    def _has_answer(self):
        """Check whether any participant answered a question.

        :return: True when at least one answer exists for the activity
        """
        self.ensure_one()
        obj_answer = self.env["employee_in_house_training_answer"].sudo()
        criteria = [("participant_id.training_id", "=", self.id)]
        return obj_answer.search_count(criteria) > 0

    def _set_test_open(self, test_type, value):
        """Open or close one test of the activity.

        :param test_type: ``pre`` or ``post``
        :param value: True to open the test, False to close it
        """
        self.ensure_one()
        self.write({"%s_test_open" % test_type: value})

    def action_open_pre_test(self):
        """Open the pre-test so participants can take it."""
        for record in self:
            record._set_test_open("pre", True)

    def action_close_pre_test(self):
        """Close the pre-test."""
        for record in self:
            record._set_test_open("pre", False)

    def action_open_post_test(self):
        """Open the post-test so participants can take it."""
        for record in self:
            record._set_test_open("post", True)

    def action_close_post_test(self):
        """Close the post-test."""
        for record in self:
            record._set_test_open("post", False)

    def _close_tests(self):
        """Close both tests of the activity."""
        self.ensure_one()
        self.write({"pre_test_open": False, "post_test_open": False})

    @ssi_decorator.post_done_action()
    def _01_close_tests_on_done(self):
        """Close both tests when the activity is done."""
        self.ensure_one()
        self._close_tests()

    @ssi_decorator.post_cancel_action()
    def _01_close_tests_on_cancel(self):
        """Close both tests when the activity is cancelled."""
        self.ensure_one()
        self._close_tests()

    @ssi_decorator.post_terminate_action()
    def _01_close_tests_on_terminate(self):
        """Close both tests when the activity is terminated."""
        self.ensure_one()
        self._close_tests()
