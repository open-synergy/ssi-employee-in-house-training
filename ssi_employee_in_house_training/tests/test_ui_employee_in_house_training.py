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

        The approval step runs as the admin user, who belongs to the
        validator group and so is a registered approver. A bypass of the
        policy check does not replace the approver role.

        :param training: draft training record
        """
        admin = cls.env.ref("base.user_admin")
        training.action_confirm()
        training.invalidate_cache()
        training.with_user(admin).action_approve_approval()
        training.invalidate_cache()

    @classmethod
    def _create_open_training_with_question(cls, location):
        """Create a training on progress that has one question.

        :param location: unique location, used as the row marker
        :return: training record
        """
        training = cls._create_training(location, location + " Employee")
        cls.env["employee_in_house_training_question"].create(
            {
                "training_id": training.id,
                "question": "TOUR EIT question?",
                "option_a": "A",
                "option_b": "B",
                "option_c": "C",
                "option_d": "D",
                "correct_answer": "a",
            }
        )
        cls._open_training(training)
        return training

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
        # 16-open-pre-test.md -- training on progress with a question.
        cls.training_open_pre = cls._create_open_training_with_question(
            "TOUR EIT LOC OpenPre"
        )
        # 17-close-pre-test.md -- training whose pre-test is open.
        cls.training_close_pre = cls._create_open_training_with_question(
            "TOUR EIT LOC ClosePre"
        )
        cls.training_close_pre.action_open_pre_test()
        # 18-open-post-test.md -- training on progress with a question.
        cls.training_open_post = cls._create_open_training_with_question(
            "TOUR EIT LOC OpenPost"
        )
        # 20-import-questions.md -- training on progress.
        cls.training_import_q = cls._create_training(
            "TOUR EIT LOC ImportQ", "TOUR EIT ImportQ Employee"
        )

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

    def test_open_pre_test(self):
        """Run the open pre-test tour of a training.

        IK: docs/employee_in_house_training/16-open-pre-test.md
        """
        self.start_tour(
            "/web",
            "ssi_employee_in_house_training_employee_in_house_training_open_pre_test",
            login="admin",
        )

    def test_close_pre_test(self):
        """Run the close pre-test tour of a training.

        IK: docs/employee_in_house_training/17-close-pre-test.md
        """
        self.start_tour(
            "/web",
            "ssi_employee_in_house_training_employee_in_house_training_close_pre_test",
            login="admin",
        )

    def test_open_post_test(self):
        """Run the open post-test tour of a training.

        IK: docs/employee_in_house_training/18-open-post-test.md
        """
        self.start_tour(
            "/web",
            "ssi_employee_in_house_training_employee_in_house_training_open_post_test",
            login="admin",
        )

    def test_import_questions(self):
        """Run the import questions tour of a training.

        The tour only opens the wizard and closes it again; it does not
        upload a file.

        IK: docs/employee_in_house_training/20-import-questions.md
        """
        self.start_tour(
            "/web",
            "ssi_employee_in_house_training_employee_in_house_training_import_questions",
            login="admin",
        )
