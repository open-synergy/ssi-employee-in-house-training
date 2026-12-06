# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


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
