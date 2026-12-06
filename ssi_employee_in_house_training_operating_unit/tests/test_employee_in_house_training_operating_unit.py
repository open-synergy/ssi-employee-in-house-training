# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestEmployeeInHouseTrainingOperatingUnit(YamlTransactionCase):
    """Scenarios of the operating unit integration of a training."""

    def test_employee_in_house_training_operating_unit(self):
        """Run the operating unit scenarios of a training.

        The scenarios cover the operating unit kept through the workflow,
        the visibility per operating unit and the access of a participant
        of another operating unit.
        """
        self.run_yaml_scenario(
            "test_data_employee_in_house_training_operating_unit.yaml"
        )
