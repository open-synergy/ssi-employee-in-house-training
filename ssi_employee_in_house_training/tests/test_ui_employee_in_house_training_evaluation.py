# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiEmployeeInHouseTrainingEvaluation(HttpSavepointCase):
    """Tour tests of the evaluation instructions."""

    @classmethod
    def _create_open_training(cls, location, participant_name, user=False):
        """Create a training on progress with one participant.

        The approval step runs as the admin user, who belongs to the
        validator group and so is a registered approver.

        :param location: unique location, used as the row marker
        :param participant_name: name of the participant employee
        :param user: optional user linked to the employee
        :return: training record
        """
        training = cls.env["employee_in_house_training"].create(
            {
                "type_id": cls.training_type.id,
                "location": location,
                "date_start": "2026-03-02",
                "date_end": "2026-03-03",
            }
        )
        employee = cls.env["hr.employee"].create(
            {"name": participant_name, "user_id": user and user.id}
        )
        cls.env["employee_in_house_training_participant"].create(
            {"training_id": training.id, "employee_id": employee.id}
        )
        admin = cls.env.ref("base.user_admin")
        training.action_confirm()
        training.invalidate_cache()
        training.with_user(admin).action_approve_approval()
        training.invalidate_cache()
        return training

    @classmethod
    def setUpClass(cls):
        """Create the records the instructions start from.

        Pre-Conditions of the IK files are prepared here, not by UI
        clicks. The shipped evaluation master is archived so the page
        of the participant only holds the two items created here.
        """
        super().setUpClass()
        obj_section = cls.env["employee_in_house_training_evaluation_section"]
        obj_section.search([]).write({"active": False})
        cls.section = obj_section.create(
            {"name": "TOUR EVAL Section Fixture", "code": "TOUR-EVAL-S", "sequence": 10}
        )
        obj_item = cls.env["employee_in_house_training_evaluation_item"]
        obj_item.create(
            {
                "name": "TOUR EVAL rating item",
                "code": "TOUR-EVAL-I1",
                "section_id": cls.section.id,
                "sequence": 10,
                "item_type": "rating",
            }
        )
        obj_item.create(
            {
                "name": "TOUR EVAL text item",
                "code": "TOUR-EVAL-I2",
                "section_id": cls.section.id,
                "sequence": 20,
                "item_type": "text",
            }
        )
        cls.training_type = cls.env["employee_in_house_training_type"].create(
            {"name": "TOUR EVAL Type", "code": "TOUR-EVAL"}
        )
        # 21-open-evaluation.md -- training on progress.
        cls._create_open_training("TOUR EVAL LOC Open", "TOUR EVAL Open Employee")
        # 22-close-evaluation.md -- training whose evaluation is open.
        training_close = cls._create_open_training(
            "TOUR EVAL LOC Close", "TOUR EVAL Close Employee"
        )
        training_close.action_open_evaluation()
        # 03-fill-evaluation.md -- participant of a training with an open
        # evaluation. The participant is a plain internal user.
        user = cls.env["res.users"].create(
            {
                "name": "TOUR EVAL Fill User",
                "login": "eit_tour_eval",
                "password": "eit_tour_eval",
                "groups_id": [(6, 0, [cls.env.ref("base.group_user").id])],
            }
        )
        training_fill = cls._create_open_training(
            "TOUR EVAL LOC Fill", "TOUR EVAL Fill Employee", user
        )
        training_fill.action_open_evaluation()

    def test_section_create(self):
        """Run the create tour of an evaluation section.

        IK: docs/employee_in_house_training_evaluation_section/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_employee_in_house_training_evaluation_section_create",
            login="admin",
        )

    def test_item_create(self):
        """Run the create tour of an evaluation item.

        IK: docs/employee_in_house_training_evaluation_item/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_employee_in_house_training_evaluation_item_create",
            login="admin",
        )

    def test_open_evaluation(self):
        """Run the open evaluation tour of a training.

        IK: docs/employee_in_house_training/21-open-evaluation.md
        """
        self.start_tour(
            "/web",
            "ssi_employee_in_house_training_"
            "employee_in_house_training_open_evaluation",
            login="admin",
        )

    def test_close_evaluation(self):
        """Run the close evaluation tour of a training.

        IK: docs/employee_in_house_training/22-close-evaluation.md
        """
        self.start_tour(
            "/web",
            "ssi_employee_in_house_training_"
            "employee_in_house_training_close_evaluation",
            login="admin",
        )

    def test_fill_evaluation(self):
        """Run the fill evaluation tour of a participant.

        IK: docs/employee_in_house_training_participant/03-fill-evaluation.md
        """
        self.start_tour(
            "/web",
            "ssi_employee_in_house_training_"
            "employee_in_house_training_participant_fill_evaluation",
            login="eit_tour_eval",
        )
