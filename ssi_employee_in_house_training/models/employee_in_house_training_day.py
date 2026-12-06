# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import uuid

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class EmployeeInHouseTrainingDay(models.Model):
    """One day of an in-house training activity.

    Every day owns a random token and a QR code that points to the
    attendance route. Scanning the code on the day itself records the
    attendance of the logged in employee.
    """

    _name = "employee_in_house_training_day"
    _description = "Employee In-House Training Day"
    _inherit = [
        "mixin.qr_code",
    ]
    _order = "training_id, date"

    training_id = fields.Many2one(
        comodel_name="employee_in_house_training",
        string="Training",
        required=True,
        ondelete="cascade",
        help="Training activity that owns this day.",
    )
    date = fields.Date(
        string="Date",
        required=True,
        help="Date of the training day.",
    )
    qr_token = fields.Char(
        string="QR Token",
        default=lambda self: uuid.uuid4().hex,
        copy=False,
        readonly=True,
        help="Random token that is encoded in the attendance QR code.",
    )
    attendance_ids = fields.One2many(
        comodel_name="employee_in_house_training_attendance",
        inverse_name="day_id",
        string="Attendances",
        help="Attendance lines of this day.",
    )
    present_count = fields.Integer(
        string="Present Count",
        compute="_compute_present_count",
        help="Number of participants that are present on this day.",
    )

    @api.depends("attendance_ids.is_present")
    def _compute_present_count(self):
        """Count the participants present on the day."""
        for record in self:
            result = len(record.attendance_ids.filtered(lambda r: r.is_present))
            record.present_count = result

    @api.constrains("qr_token")
    def _check_qr_token(self):
        """Validate that the QR token is unique."""
        for record in self:
            if not record.qr_token:
                continue
            criteria = [
                ("qr_token", "=", record.qr_token),
                ("id", "!=", record.id),
            ]
            if self.env[self._name].sudo().search_count(criteria) > 0:
                error_message = _(
                    "Context: Validate QR token\n"
                    "Database ID: %s\n"
                    "Problem: QR token is not unique\n"
                    "Solution: Use another token"
                ) % (record.id)
                raise ValidationError(error_message)

    def _get_qr_standard_content(self):
        """Build the QR content: the attendance URL of this day.

        :return: absolute URL of the attendance route with the token
        """
        self.ensure_one()
        return "%s/in_house_training/attend/%s" % (self.get_base_url(), self.qr_token)

    def _prepare_attendance_result(self, status, message):
        """Build the result of an attendance request.

        :param status: ``present``, ``already`` or ``rejected``
        :param message: text that is shown to the user
        :return: dictionary with the status and the message
        """
        self.ensure_one()
        return {
            "status": status,
            "message": message,
            "training": self.training_id.display_name,
            "date": self.date,
        }

    def process_attendance(self, user):
        """Record the attendance of a user scanned from the QR code.

        The request is rejected when the activity is not open, when
        the date of the user does not match the day, or when the user
        has no employee in the company of the activity. An employee
        that is not a participant becomes an unplanned participant.
        Scanning again is a success without any change.

        :param user: ``res.users`` record that scans the code
        :return: dictionary with ``status`` and ``message``
        """
        self.ensure_one()
        training = self.training_id
        if training.state != "open":
            return self._prepare_attendance_result(
                "rejected", _("The training activity is not open.")
            )
        today = fields.Date.context_today(self.with_user(user))
        if today != self.date:
            return self._prepare_attendance_result(
                "rejected", _("This QR code is not valid today.")
            )
        employee = (
            self.env["hr.employee"]
            .sudo()
            .search(
                [
                    ("user_id", "=", user.id),
                    ("company_id", "=", training.company_id.id),
                ],
                limit=1,
            )
        )
        if not employee:
            return self._prepare_attendance_result(
                "rejected", _("No employee is linked to your user.")
            )
        # All checks passed, writes below use sudo
        training = training.sudo()
        participant = training.participant_ids.filtered(
            lambda r: r.employee_id == employee
        )[:1]
        if not participant:
            participant = self.env["employee_in_house_training_participant"].create(
                {
                    "training_id": training.id,
                    "employee_id": employee.id,
                    "is_not_planned": True,
                }
            )
        attendance = participant.attendance_ids.filtered(lambda r: r.day_id == self)[:1]
        if not attendance:
            attendance = self.env["employee_in_house_training_attendance"].create(
                {"participant_id": participant.id, "day_id": self.id}
            )
        if attendance.is_present:
            return self._prepare_attendance_result(
                "already", _("Your attendance has already been recorded.")
            )
        attendance.write(
            {
                "is_present": True,
                "attend_time": fields.Datetime.now(),
            }
        )
        return self._prepare_attendance_result(
            "present", _("Your attendance has been recorded.")
        )
