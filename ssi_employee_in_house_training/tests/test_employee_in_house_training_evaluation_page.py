# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from datetime import datetime

from odoo_yaml_test import YamlTransactionCase

from odoo.exceptions import AccessError, UserError
from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestEmployeeInHouseTrainingEvaluationPage(YamlTransactionCase):
    """Unit tests of the data API behind the evaluation page."""

    def setUp(self):
        """Create a running training with an own evaluation master.

        Fixture built with Python because the checks below read the
        return value of a method (P1, L-01).
        """
        super().setUp()
        self.env["employee_in_house_training_evaluation_section"].search([]).write(
            {"active": False}
        )
        obj_section = self.env["employee_in_house_training_evaluation_section"]
        obj_item = self.env["employee_in_house_training_evaluation_item"]
        self.section_b = obj_section.create(
            {"name": "EVP B", "code": "EVP-B", "sequence": 20}
        )
        self.section_a = obj_section.create(
            {"name": "EVP A", "code": "EVP-A", "sequence": 10}
        )
        self.item_a2 = obj_item.create(self._item_vals("A2", self.section_a, 20))
        self.item_a1 = obj_item.create(self._item_vals("A1", self.section_a, 10))
        self.item_b1 = obj_item.create(
            self._item_vals("B1", self.section_b, 10, "text")
        )
        training_type = self.env["employee_in_house_training_type"].create(
            {"name": "EVP Type", "code": "EVP-TYPE"}
        )
        self.user = self.env["res.users"].create(
            {"name": "EVP User", "login": "evp_user"}
        )
        self.other_user = self.env["res.users"].create(
            {"name": "EVP Other", "login": "evp_other"}
        )
        employee = self.env["hr.employee"].create(
            {"name": "EVP Employee", "user_id": self.user.id}
        )
        self.partner = self.env["res.partner"].create({"name": "EVP Trainer"})
        self.training = self.env["employee_in_house_training"].create(
            {
                "type_id": training_type.id,
                "date_start": "2026-04-06",
                "date_end": "2026-04-07",
                "trainer_partner_ids": [(6, 0, [self.partner.id])],
            }
        )
        self.participant = self.env["employee_in_house_training_participant"].create(
            {"training_id": self.training.id, "employee_id": employee.id}
        )
        self.training.action_confirm()
        self.training.invalidate_cache()
        admin = self.env.ref("base.user_admin")
        self.training.with_user(admin).action_approve_approval()
        self.training.invalidate_cache()
        self.training.action_open_evaluation()

    def _item_vals(self, name, section, sequence, item_type="rating"):
        """Build the values of an evaluation item.

        :param name: name and code suffix of the item
        :param section: section record of the item
        :param sequence: sequence of the item
        :param item_type: ``rating`` or ``text``
        :return: dict of values for ``create``
        """
        return {
            "name": "EVP item %s" % name,
            "code": "EVP-I-%s" % name,
            "section_id": section.id,
            "sequence": sequence,
            "item_type": item_type,
        }

    def test_get_evaluation_data(self):
        """Sections and items come in order, with the saved answers.

        The return value of the method is checked, which the YAML
        runner cannot do (P1, L-01).
        """
        participant = self.participant.with_user(self.user)
        data = participant.get_evaluation_data()
        self.assertEqual(
            [section["id"] for section in data["sections"]],
            [self.section_a.id, self.section_b.id],
        )
        self.assertEqual(
            [item["id"] for item in data["sections"][0]["items"]],
            [self.item_a1.id, self.item_a2.id],
        )
        self.assertEqual(data["sections"][1]["items"][0]["item_type"], "text")
        self.assertFalse(data["submitted"])
        participant.save_evaluation_answer(self.item_a1.id, 4, False)
        participant.save_evaluation_answer(self.item_b1.id, 0, "Good")
        data = participant.get_evaluation_data()
        self.assertEqual(data["sections"][0]["items"][0]["rating"], 4)
        self.assertEqual(data["sections"][1]["items"][0]["text"], "Good")

    def test_trainers_on_trainer_section(self):
        """Only the section of the trainer lists the trainers.

        Reads the return value of the method (P1, L-01).
        """
        trainer_section = self.env.ref(
            "ssi_employee_in_house_training."
            "employee_in_house_training_evaluation_section_trainer"
        )
        trainer_section.write({"active": True})
        data = self.participant.with_user(self.user).get_evaluation_data()
        by_id = {section["id"]: section for section in data["sections"]}
        self.assertEqual(by_id[trainer_section.id]["trainers"], ["EVP Trainer"])
        self.assertEqual(by_id[self.section_a.id]["trainers"], [])

    def test_start_time_is_filled_once(self):
        """The first call fills the start time, the second keeps it.

        Reads the return value of the method (P1, L-01).
        """
        participant = self.participant.with_user(self.user)
        self.assertFalse(self.participant.evaluation_start_time)
        participant.get_evaluation_data()
        self.assertTrue(self.participant.evaluation_start_time)
        fixed = datetime(2026, 1, 1, 8, 0, 0)
        self.participant.write({"evaluation_start_time": fixed})
        participant.get_evaluation_data()
        self.assertEqual(self.participant.evaluation_start_time, fixed)

    def test_start_action(self):
        """The start action returns the client action of the page.

        Reads the return value of the method (P1, L-01).
        """
        participant = self.participant.with_user(self.user)
        action = participant.action_start_evaluation()
        self.assertEqual(action["type"], "ir.actions.client")
        self.assertEqual(
            action["tag"], "ssi_employee_in_house_training.evaluation_page"
        )
        self.assertEqual(action["params"]["participant_id"], self.participant.id)
        with self.assertRaises(AccessError):
            self.participant.with_user(self.other_user).action_start_evaluation()

    def test_item_outside_evaluation_is_rejected(self):
        """An archived item cannot be answered.

        Reads the return value of the method (P1, L-01).
        """
        self.item_a2.write({"active": False})
        participant = self.participant.with_user(self.user)
        with self.assertRaises(UserError):
            participant.save_evaluation_answer(self.item_a2.id, 3, False)
        data = participant.get_evaluation_data()
        self.assertEqual(len(data["sections"][0]["items"]), 1)

    def test_submitted_page_is_read_only(self):
        """A submitted evaluation is returned in read mode.

        Reads the return value of the method (P1, L-01).
        """
        participant = self.participant.with_user(self.user)
        participant.save_evaluation_answer(self.item_a1.id, 4, False)
        participant.save_evaluation_answer(self.item_a2.id, 2, False)
        participant.save_evaluation_answer(self.item_b1.id, 0, "Ok")
        score = participant.submit_evaluation()
        self.assertEqual(score, 3.0)
        data = participant.get_evaluation_data()
        self.assertTrue(data["submitted"])
        self.assertEqual(data["score"], 3.0)
        self.training.action_close_evaluation()
        data = participant.get_evaluation_data()
        self.assertTrue(data["submitted"])
        with self.assertRaises(UserError):
            participant.action_start_evaluation()
