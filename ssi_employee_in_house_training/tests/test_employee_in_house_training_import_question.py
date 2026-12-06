# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import base64
import io

import openpyxl
from odoo_yaml_test import YamlTransactionCase

from odoo.exceptions import UserError
from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestEmployeeInHouseTrainingImportQuestion(YamlTransactionCase):
    """Unit tests of the import questions wizard."""

    def setUp(self):
        """Create a draft training that has no question yet.

        Fixture built with Python because the workbook is encoded in
        base64 (P10, L-11).
        """
        super().setUp()
        training_type = self.env["employee_in_house_training_type"].create(
            {"name": "EIT Import Question Type", "code": "EIT-IMPQ"}
        )
        self.training = self.env["employee_in_house_training"].create(
            {
                "type_id": training_type.id,
                "date_start": "2026-03-02",
                "date_end": "2026-03-03",
            }
        )

    def _make_wizard(self, rows):
        """Build a wizard that holds a workbook with the given rows.

        :param rows: list of seven cell tuples for the data rows
        :return: wizard record with the encoded file
        """
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.append(["Question", "A", "B", "C", "D", "E", "Key"])
        for row in rows:
            sheet.append(list(row))
        buffer = io.BytesIO()
        workbook.save(buffer)
        return self.env["employee_in_house_training_import_question"].create(
            {
                "training_id": self.training.id,
                "file": base64.b64encode(buffer.getvalue()),
                "filename": "questions.xlsx",
            }
        )

    def test_import_valid_rows(self):
        """Three valid rows create three questions (P10, L-11).

        An upper case key is accepted and option E stays optional.
        """
        wizard = self._make_wizard(
            [
                ("Q1?", "a1", "b1", "c1", "d1", None, "A"),
                ("Q2?", "a2", "b2", "c2", "d2", "e2", "E"),
                ("Q3?", "a3", "b3", "c3", "d3", None, "c"),
            ]
        )
        wizard.action_import()
        questions = self.training.question_ids
        self.assertEqual(questions.mapped("question"), ["Q1?", "Q2?", "Q3?"])
        self.assertEqual(
            [question.correct_answer for question in questions], ["a", "e", "c"]
        )

    def test_import_invalid_rows_import_nothing(self):
        """Invalid rows are all reported and nothing is written (P10, L-11)."""
        wizard = self._make_wizard(
            [
                ("Q1?", "a1", "b1", "c1", "d1", None, "a"),
                ("Q2?", "a2", "b2", "c2", "d2", None, "x"),
                ("Q3?", "a3", "b3", "c3", "d3", None, "e"),
            ]
        )
        with self.assertRaises(UserError) as caught:
            wizard.action_import()
        message = str(caught.exception)
        self.assertIn("Row 3", message)
        self.assertIn("Row 4", message)
        self.assertEqual(len(self.training.question_ids), 0)

    def test_import_refused_after_answers(self):
        """A training that has answers refuses the import (P10, L-11).

        The fixture takes the training to the open state, opens the
        pre-test and records one answer.
        """
        user = self.env["res.users"].create(
            {"name": "EIT Import Q User", "login": "eit_impq_user"}
        )
        employee = self.env["hr.employee"].create(
            {"name": "EIT Import Q Employee", "user_id": user.id}
        )
        participant = self.env["employee_in_house_training_participant"].create(
            {"training_id": self.training.id, "employee_id": employee.id}
        )
        question = self.env["employee_in_house_training_question"].create(
            {
                "training_id": self.training.id,
                "question": "Existing?",
                "option_a": "A",
                "option_b": "B",
                "option_c": "C",
                "option_d": "D",
                "correct_answer": "a",
            }
        )
        self.training.action_confirm()
        self.training.invalidate_cache()
        admin = self.env.ref("base.user_admin")
        self.training.with_user(admin).action_approve_approval()
        self.training.invalidate_cache()
        self.training.action_open_pre_test()
        participant.with_user(user).save_answer("pre", question.id, "a")
        wizard = self._make_wizard([("Q1?", "a1", "b1", "c1", "d1", None, "a")])
        with self.assertRaises(UserError):
            wizard.action_import()
        self.assertEqual(len(self.training.question_ids), 1)

    def test_download_template(self):
        """The template button returns an ``act_url`` action (P1, L-01)."""
        action = self._make_wizard([]).action_download_template()
        self.assertEqual(action["type"], "ir.actions.act_url")
        self.assertIn("/web/content/", action["url"])
