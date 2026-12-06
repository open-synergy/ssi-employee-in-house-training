# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestEmployeeInHouseTrainingAttendanceReport(YamlTransactionCase):
    """Unit tests of the attendance report of a training."""

    def setUp(self):
        """Create a four day training with two participants.

        Fixture built with Python because the checks below read the
        rendered report and the data of the report (P1, P8).
        """
        super().setUp()
        training_type = self.env["employee_in_house_training_type"].create(
            {"name": "EAR Type", "code": "EAR-TYPE"}
        )
        obj_employee = self.env["hr.employee"]
        self.employee_a = obj_employee.create({"name": "EAR Employee A"})
        self.employee_b = obj_employee.create({"name": "EAR Employee B"})
        self.training = self.env["employee_in_house_training"].create(
            {
                "type_id": training_type.id,
                "date_start": "2026-05-04",
                "date_end": "2026-05-07",
                "attendance_threshold": 70.0,
            }
        )
        obj_participant = self.env["employee_in_house_training_participant"]
        self.part_a = obj_participant.create(
            {"training_id": self.training.id, "employee_id": self.employee_a.id}
        )
        self.part_b = obj_participant.create(
            {"training_id": self.training.id, "employee_id": self.employee_b.id}
        )
        self.training.action_confirm()
        self.training.invalidate_cache()
        admin = self.env.ref("base.user_admin")
        self.training.with_user(admin).action_approve_approval()
        self.training.invalidate_cache()
        for line in self.part_a.attendance_ids.sorted("date")[:3]:
            line.write({"is_present": True})
        for line in self.part_b.attendance_ids.sorted("date")[:1]:
            line.write({"is_present": True})
        self.part_a.write(
            {
                "pre_test_submitted": True,
                "pre_test_score": 2.0,
                "post_test_submitted": True,
                "post_test_score": 4.0,
                "evaluation_submitted": True,
                "evaluation_score": 4.5,
            }
        )
        self.part_b.write({"pre_test_submitted": True, "pre_test_score": 4.0})

    def test_report_data(self):
        """The rows hold marks, rates, scores and the averages.

        Reads the return value of the method (P1, L-01).
        """
        data = self.training._get_attendance_report_data()
        self.assertEqual(len(data["days"]), 4)
        rows = {row["employee"]: row for row in data["rows"]}
        row_a = rows["EAR Employee A"]
        self.assertEqual(row_a["marks"], [True, True, True, False])
        self.assertEqual(row_a["attendance_rate"], 75.0)
        self.assertTrue(row_a["is_attendance_passed"])
        self.assertEqual(row_a["evaluation"], 4.5)
        row_b = rows["EAR Employee B"]
        self.assertEqual(row_b["attendance_rate"], 25.0)
        self.assertFalse(row_b["is_attendance_passed"])
        self.assertEqual(row_b["pre_test"], 4.0)
        self.assertIsNone(row_b["post_test"])
        self.assertIsNone(row_b["evaluation"])
        self.assertEqual(data["average"]["attendance_rate"], 50.0)
        self.assertEqual(data["average"]["pre_test"], 3.0)
        self.assertEqual(data["average"]["post_test"], 4.0)
        self.assertEqual(data["average"]["evaluation"], 4.5)

    def test_report_html(self):
        """The rendered report shows the rates, threshold and average.

        Renders the report and reads the HTML (P8, L-01, L-19).
        """
        report = self.env.ref(
            "ssi_employee_in_house_training."
            "action_report_employee_in_house_training_attendance"
        )
        html, _report_type = report._render_qweb_html(self.training.ids)
        content = html.decode("utf-8")
        self.assertIn("EAR Employee A", content)
        self.assertIn("75.00", content)
        self.assertIn("25.00", content)
        self.assertIn("70.00", content)
        self.assertIn("4.50", content)
        self.assertIn("Average", content)
