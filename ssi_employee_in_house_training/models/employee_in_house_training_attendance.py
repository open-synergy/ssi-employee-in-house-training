# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class EmployeeInHouseTrainingAttendance(models.Model):
    """Attendance of one participant on one training day."""

    _name = "employee_in_house_training_attendance"
    _description = "Employee In-House Training Attendance"
    _order = "participant_id, date"

    participant_id = fields.Many2one(
        comodel_name="employee_in_house_training_participant",
        string="Participant",
        required=True,
        ondelete="cascade",
        help="Participant that owns this attendance line.",
    )
    day_id = fields.Many2one(
        comodel_name="employee_in_house_training_day",
        string="Day",
        required=True,
        ondelete="cascade",
        help="Training day of this attendance line.",
    )
    date = fields.Date(
        string="Date",
        related="day_id.date",
        store=True,
        help="Date of the training day.",
    )
    is_present = fields.Boolean(
        string="Present",
        help="Checked when the participant is present on the day. "
        "It can be corrected by the user while the activity is open.",
    )
    attend_time = fields.Datetime(
        string="Attend Time",
        readonly=True,
        help="Time when the attendance was recorded by the QR code.",
    )

    @api.constrains("participant_id", "day_id")
    def _check_duplicate_attendance(self):
        """Validate one attendance per participant and day."""
        for record in self:
            criteria = [
                ("participant_id", "=", record.participant_id.id),
                ("day_id", "=", record.day_id.id),
                ("id", "!=", record.id),
            ]
            if self.search_count(criteria) > 0:
                error_message = _(
                    "Context: Validate attendance\n"
                    "Database ID: %s\n"
                    "Problem: Attendance of the day already exists\n"
                    "Solution: Remove the duplicated attendance"
                ) % (record.id)
                raise ValidationError(error_message)
