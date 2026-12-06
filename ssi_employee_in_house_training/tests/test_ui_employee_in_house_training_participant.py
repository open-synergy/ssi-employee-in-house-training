# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiEmployeeInHouseTrainingParticipant(HttpSavepointCase):
    """Tour tests of the participant test instructions."""

    @classmethod
    def setUpClass(cls):
        """Create a training on progress with an open pre-test.

        The participant is a plain internal user. Pre-Conditions of the
        IK files are prepared here, not by UI clicks.
        """
        super().setUpClass()
        training_type = cls.env["employee_in_house_training_type"].create(
            {"name": "TOUR EIT Take Type", "code": "TOUR-EIT-TAKE"}
        )
        cls.user = cls.env["res.users"].create(
            {
                "name": "TOUR EIT Take User",
                "login": "eit_tour_take",
                "password": "eit_tour_take",
                "groups_id": [(6, 0, [cls.env.ref("base.group_user").id])],
            }
        )
        employee = cls.env["hr.employee"].create(
            {"name": "TOUR EIT Take Employee", "user_id": cls.user.id}
        )
        cls.training = cls.env["employee_in_house_training"].create(
            {
                "type_id": training_type.id,
                "date_start": "2026-03-02",
                "date_end": "2026-03-03",
            }
        )
        cls.env["employee_in_house_training_participant"].create(
            {"training_id": cls.training.id, "employee_id": employee.id}
        )
        for index in (1, 2):
            cls.env["employee_in_house_training_question"].create(
                {
                    "training_id": cls.training.id,
                    "sequence": index * 10,
                    "question": "TOUR EIT take question %s?" % index,
                    "option_a": "A",
                    "option_b": "B",
                    "option_c": "C",
                    "option_d": "D",
                    "correct_answer": "a",
                }
            )
        admin = cls.env.ref("base.user_admin")
        cls.training.action_confirm()
        cls.training.invalidate_cache()
        cls.training.with_user(admin).action_approve_approval()
        cls.training.invalidate_cache()
        cls.training.action_open_pre_test()

    def test_take_pre_test(self):
        """Run the take pre-test tour of a participant.

        IK: docs/employee_in_house_training_participant/01-take-pre-test.md
        """
        self.start_tour(
            "/web",
            "ssi_employee_in_house_training_"
            "employee_in_house_training_participant_take_pre_test",
            login="eit_tour_take",
        )
