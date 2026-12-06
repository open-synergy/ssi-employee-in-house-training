# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from datetime import datetime

from odoo_yaml_test import YamlTransactionCase

from odoo.exceptions import UserError
from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestEmployeeInHouseTrainingTestPage(YamlTransactionCase):
    """Unit tests of the data API behind the test page."""

    def setUp(self):
        """Create an open training with two questions and a participant.

        Fixture built with Python because the checks below read the
        return value of a method (P1, L-01).
        """
        super().setUp()
        training_type = self.env["employee_in_house_training_type"].create(
            {"name": "EIT Page Type", "code": "EIT-PAGE"}
        )
        self.user = self.env["res.users"].create(
            {"name": "EIT Page User", "login": "eit_page_user"}
        )
        employee = self.env["hr.employee"].create(
            {"name": "EIT Page Employee", "user_id": self.user.id}
        )
        self.training = self.env["employee_in_house_training"].create(
            {
                "type_id": training_type.id,
                "date_start": "2026-03-02",
                "date_end": "2026-03-03",
            }
        )
        self.participant = self.env["employee_in_house_training_participant"].create(
            {"training_id": self.training.id, "employee_id": employee.id}
        )
        obj_question = self.env["employee_in_house_training_question"]
        self.question_b = obj_question.create(self._question_vals("Second?", 20))
        self.question_a = obj_question.create(self._question_vals("First?", 10))
        self.training.action_confirm()
        self.training.invalidate_cache()
        admin = self.env.ref("base.user_admin")
        self.training.with_user(admin).action_approve_approval()
        self.training.invalidate_cache()
        self.training.action_open_pre_test()

    def _question_vals(self, text, sequence):
        """Build the values of a question of the training.

        :param text: text of the question
        :param sequence: sequence of the question
        :return: dict of values for ``create``
        """
        return {
            "training_id": self.training.id,
            "sequence": sequence,
            "question": text,
            "option_a": "A",
            "option_b": "B",
            "option_c": "C",
            "option_d": "D",
            "correct_answer": "a",
        }

    def test_get_test_data(self):
        """Questions come in order, without the key, with saved answers.

        The return value of the method is checked, which the YAML
        runner cannot do (P1, L-01).
        """
        participant = self.participant.with_user(self.user)
        data = participant.get_test_data("pre")
        self.assertEqual(
            [question["id"] for question in data["questions"]],
            [self.question_a.id, self.question_b.id],
        )
        for question in data["questions"]:
            self.assertNotIn("correct_answer", question)
            self.assertEqual([opt["key"] for opt in question["options"]], list("abcd"))
        self.assertEqual(data["answers"], {})
        self.assertFalse(data["submitted"])
        participant.save_answer("pre", self.question_a.id, "b")
        data = participant.get_test_data("pre")
        self.assertEqual(data["answers"], {self.question_a.id: "b"})

    def test_start_time_is_filled_once(self):
        """The first call fills the start time, the second keeps it.

        Reads the return value of the method (P1, L-01).
        """
        participant = self.participant.with_user(self.user)
        self.assertFalse(self.participant.pre_test_start_time)
        participant.get_test_data("pre")
        self.assertTrue(self.participant.pre_test_start_time)
        fixed = datetime(2026, 1, 1, 8, 0, 0)
        self.participant.write({"pre_test_start_time": fixed})
        participant.get_test_data("pre")
        self.assertEqual(self.participant.pre_test_start_time, fixed)

    def test_start_action(self):
        """The start action returns the client action of the page.

        Reads the return value of the method (P1, L-01).
        """
        participant = self.participant.with_user(self.user)
        action = participant.action_start_pre_test()
        self.assertEqual(action["type"], "ir.actions.client")
        self.assertEqual(action["tag"], "ssi_employee_in_house_training.test_page")
        self.assertEqual(action["params"]["participant_id"], self.participant.id)
        self.assertEqual(action["params"]["test_type"], "pre")
        with self.assertRaises(UserError):
            participant.action_start_post_test()
