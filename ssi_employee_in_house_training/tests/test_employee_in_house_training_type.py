# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestEmployeeInHouseTrainingType(YamlTransactionCase):
    """Unit tests of the in-house training type master data."""

    def test_employee_in_house_training_type(self):
        """Run the YAML scenarios of the training type master data."""
        self.run_yaml_scenario("test_data_employee_in_house_training_type.yaml")
