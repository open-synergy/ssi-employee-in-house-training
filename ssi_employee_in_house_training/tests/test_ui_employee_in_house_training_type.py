# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiEmployeeInHouseTrainingType(HttpSavepointCase):
    """Tour tests of the in-house training type instructions."""

    def test_create(self):
        """Run the create tour of a training type.

        IK: docs/employee_in_house_training_type/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_employee_in_house_training_employee_in_house_training_type_create",
            login="admin",
        )
