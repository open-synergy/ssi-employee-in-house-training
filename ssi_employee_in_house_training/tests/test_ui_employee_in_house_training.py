# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiEmployeeInHouseTraining(HttpSavepointCase):
    """Tour tests of the in-house training instructions."""

    @classmethod
    def _create_training(cls, location, participant_name):
        """Create a draft training that has one participant.

        :param location: unique location, used as the row marker
        :param participant_name: name of the employee that is added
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
        employee = cls.env["hr.employee"].create({"name": participant_name})
        cls.env["employee_in_house_training_participant"].create(
            {"training_id": training.id, "employee_id": employee.id}
        )
        return training

    @classmethod
    def _open_training(cls, training):
        """Move a training to the open state through its actions.

        The superuser is not a registered approver, so the policy check
        is bypassed on the approval step of this fixture.

        :param training: draft training record
        """
        training.action_confirm()
        training.invalidate_cache()
        training.with_context(bypass_policy_check=True).action_approve_approval()

    @classmethod
    def setUpClass(cls):
        """Create the records the instructions start from.

        Pre-Conditions of the IK files are prepared here, not by UI
        clicks.
        """
        super().setUpClass()
        cls.training_type = cls.env["employee_in_house_training_type"].create(
            {"name": "TOUR EIT Type", "code": "TOUR-EIT"}
        )
        cls.cancel_reason = cls.env["base.cancel_reason"].create(
            {
                "name": "TOUR EIT Cancel Reason",
                "code": "TOUR-EIT-CANCEL",
                "global_use": True,
            }
        )
        # 04-confirm.md -- draft training with a participant.
        cls.training_confirm = cls._create_training(
            "TOUR EIT LOC Confirm", "TOUR EIT Confirm Employee"
        )
        # 05-approve.md -- training that waits for approval.
        cls.training_approve = cls._create_training(
            "TOUR EIT LOC Approve", "TOUR EIT Approve Employee"
        )
        cls.training_approve.action_confirm()
        # 09-finish.md -- training on progress.
        cls.training_finish = cls._create_training(
            "TOUR EIT LOC Finish", "TOUR EIT Finish Employee"
        )
        cls._open_training(cls.training_finish)
        # 10-cancel.md -- training on progress.
        cls.training_cancel = cls._create_training(
            "TOUR EIT LOC Cancel", "TOUR EIT Cancel Employee"
        )
        cls._open_training(cls.training_cancel)

    def test_create(self):
        """Run the create tour of a training.

        IK: docs/employee_in_house_training/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_employee_in_house_training_employee_in_house_training_create",
            login="admin",
        )

    def test_confirm(self):
        """Run the confirm tour of a training.

        IK: docs/employee_in_house_training/04-confirm.md
        """
        self.start_tour(
            "/web",
            "ssi_employee_in_house_training_employee_in_house_training_confirm",
            login="admin",
        )

    def test_approve(self):
        """Run the approve tour of a training.

        IK: docs/employee_in_house_training/05-approve.md
        """
        self.start_tour(
            "/web",
            "ssi_employee_in_house_training_employee_in_house_training_approve",
            login="admin",
        )

    def test_finish(self):
        """Run the finish tour of a training.

        IK: docs/employee_in_house_training/09-finish.md
        """
        self.start_tour(
            "/web",
            "ssi_employee_in_house_training_employee_in_house_training_finish",
            login="admin",
        )

    def test_cancel(self):
        """Run the cancel tour of a training.

        IK: docs/employee_in_house_training/10-cancel.md
        """
        self.start_tour(
            "/web",
            "ssi_employee_in_house_training_employee_in_house_training_cancel",
            login="admin",
        )
