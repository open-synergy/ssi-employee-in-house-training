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
class TestEmployeeInHouseTrainingImport(YamlTransactionCase):
    """Unit tests of the import participants wizard."""

    def setUp(self):
        """Create the type, the training and two employees.

        Fixture built with Python because the workbook is encoded in
        base64 (P10, L-11).
        """
        super().setUp()
        self.training_type = self.env["employee_in_house_training_type"].create(
            {"name": "EIT Import Type", "code": "EIT-IMP"}
        )
        self.training = self.env["employee_in_house_training"].create(
            {
                "type_id": self.training_type.id,
                "date_start": "2026-03-02",
                "date_end": "2026-03-03",
            }
        )
        obj_employee = self.env["hr.employee"]
        self.emp1 = obj_employee.create(
            {"name": "EIT Import One", "identification_id": "EITIMP001"}
        )
        self.emp2 = obj_employee.create(
            {"name": "EIT Import Two", "identification_id": "EITIMP002"}
        )

    def _make_wizard(self, rows):
        """Build a wizard that holds a workbook with the given rows.

        :param rows: list of ``(code, name)`` tuples for data rows
        :return: wizard record with the encoded file
        """
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.append(["Employee Code", "Employee Name"])
        for row in rows:
            sheet.append(list(row))
        buffer = io.BytesIO()
        workbook.save(buffer)
        return self.env["employee_in_house_training_import_participant"].create(
            {
                "training_id": self.training.id,
                "file": base64.b64encode(buffer.getvalue()),
                "filename": "participants.xlsx",
            }
        )

    def test_import_valid_rows(self):
        """Two valid rows create two participants (P10, L-11)."""
        wizard = self._make_wizard(
            [("EITIMP001", "EIT Import One"), ("EITIMP002", "EIT Import Two")]
        )
        wizard.action_import()
        self.assertEqual(
            self.training.participant_ids.mapped("employee_id"),
            self.emp1 | self.emp2,
        )

    def test_import_invalid_rows_import_nothing(self):
        """Unknown code and wrong name stop the whole import (P10, L-11).

        The error names both row numbers and no participant is added.
        """
        wizard = self._make_wizard(
            [
                ("EITIMP001", "EIT Import One"),
                ("EITUNKNOWN", "Nobody"),
                ("EITIMP002", "Wrong Name"),
            ]
        )
        with self.assertRaises(UserError) as caught:
            wizard.action_import()
        message = str(caught.exception)
        self.assertIn("Row 3", message)
        self.assertIn("Row 4", message)
        self.assertEqual(len(self.training.participant_ids), 0)

    def test_download_template(self):
        """The template button returns an ``act_url`` action (P1).

        The return value of the method is checked, which the YAML
        runner cannot do (L-01).
        """
        wizard = self._make_wizard([])
        action = wizard.action_download_template()
        self.assertEqual(action["type"], "ir.actions.act_url")
        self.assertIn("/web/content/", action["url"])
