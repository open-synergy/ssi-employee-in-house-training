# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestEmployeeInHouseTrainingController(HttpSavepointCase):
    """HTTP tests of the attendance QR route (P7, L-19)."""

    @classmethod
    def _create_training(cls, date_start, date_end):
        """Create a draft training for the given dates.

        :param date_start: first day of the activity
        :param date_end: last day of the activity
        :return: training record
        """
        return cls.env["employee_in_house_training"].create(
            {
                "type_id": cls.training_type.id,
                "date_start": date_start,
                "date_end": date_end,
            }
        )

    @classmethod
    def _create_user(cls, login):
        """Create an internal user with an employee record.

        :param login: login, also used as password and employee name
        :return: tuple of user and employee records
        """
        user = cls.env["res.users"].create(
            {
                "name": login,
                "login": login,
                "password": login,
                "groups_id": [(6, 0, [cls.env.ref("base.group_user").id])],
            }
        )
        employee = cls.env["hr.employee"].create({"name": login, "user_id": user.id})
        return user, employee

    @classmethod
    def setUpClass(cls):
        """Create an open training of two days and the test users.

        The first day is today in the timezone of the users.
        """
        super().setUpClass()
        cls.training_type = cls.env["employee_in_house_training_type"].create(
            {"name": "EIT HTTP Type", "code": "EIT-HTTP"}
        )
        cls.user_a, cls.emp_a = cls._create_user("eit_http_a")
        cls.user_b, cls.emp_b = cls._create_user("eit_http_b")
        today = fields.Date.context_today(cls.env["res.users"].with_user(cls.user_a))
        tomorrow = fields.Date.add(today, days=1)
        cls.training = cls._create_training(today, tomorrow)
        cls.env["employee_in_house_training_participant"].create(
            {"training_id": cls.training.id, "employee_id": cls.emp_a.id}
        )
        admin = cls.env.ref("base.user_admin")
        cls.training.action_confirm()
        cls.training.invalidate_cache()
        cls.training.with_user(admin).action_approve_approval()
        cls.training.invalidate_cache()
        cls.day_today = cls.training.day_ids.filtered(lambda r: r.date == today)
        cls.day_tomorrow = cls.training.day_ids.filtered(lambda r: r.date == tomorrow)

    def _scan(self, login, day):
        """Open the QR URL of a day as a logged in user.

        :param login: login of the user that scans
        :param day: training day record whose token is scanned
        :return: response of the request
        """
        self.authenticate(login, login)
        response = self.url_open("/in_house_training/attend/%s" % day.qr_token)
        self.env["employee_in_house_training_attendance"].invalidate_cache()
        return response

    def _present_lines(self, employee):
        """Return the present attendance lines of an employee.

        :param employee: employee record
        :return: attendance records marked present
        """
        return self.env["employee_in_house_training_attendance"].search(
            [
                ("participant_id.training_id", "=", self.training.id),
                ("participant_id.employee_id", "=", employee.id),
                ("is_present", "=", True),
            ]
        )

    def test_attend_and_repeat(self):
        """Scanning marks the day present and scanning again is a no-op.

        P7, L-19: controller route and HTTP request.
        """
        response = self._scan("eit_http_a", self.day_today)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("alert-danger", response.text)
        present = self._present_lines(self.emp_a)
        self.assertEqual(present.day_id, self.day_today)
        first_time = present.attend_time
        response = self._scan("eit_http_a", self.day_today)
        self.assertNotIn("alert-danger", response.text)
        present = self._present_lines(self.emp_a)
        self.assertEqual(len(present), 1)
        self.assertEqual(present.attend_time, first_time)

    def test_token_of_another_day_is_rejected(self):
        """The token of a day that is not today is rejected.

        P7, L-19: controller route and HTTP request.
        """
        response = self._scan("eit_http_a", self.day_tomorrow)
        self.assertIn("alert-danger", response.text)
        self.assertFalse(self._present_lines(self.emp_a))

    def test_employee_not_planned_becomes_participant(self):
        """A scan of an unlisted employee adds an unplanned participant.

        The participant receives an attendance line for every day.
        P7, L-19: controller route and HTTP request.
        """
        response = self._scan("eit_http_b", self.day_today)
        self.assertNotIn("alert-danger", response.text)
        participant = self.training.participant_ids.filtered(
            lambda r: r.employee_id == self.emp_b
        )
        self.assertTrue(participant.is_not_planned)
        self.assertEqual(len(participant.attendance_ids), 2)
        self.assertEqual(
            participant.attendance_ids.filtered("is_present").day_id, self.day_today
        )

    def test_training_not_open_is_rejected(self):
        """A scan for an activity that is not open is rejected.

        P7, L-19: controller route and HTTP request.
        """
        today = self.day_today.date
        training = self._create_training(today, today)
        self.env["employee_in_house_training_participant"].create(
            {"training_id": training.id, "employee_id": self.emp_a.id}
        )
        training.action_confirm()
        day = training.day_ids
        response = self._scan("eit_http_a", day)
        self.assertIn("alert-danger", response.text)
        self.assertFalse(day.attendance_ids.filtered("is_present"))
