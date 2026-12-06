# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import base64
import io

from odoo import _, fields, models
from odoo.exceptions import UserError

try:
    import openpyxl
except ImportError:  # pragma: no cover
    openpyxl = None


class EmployeeInHouseTrainingImportParticipant(models.TransientModel):
    """Wizard that imports training participants from an Excel file.

    Column A of the sheet holds the employee code and column B holds
    the employee name, which is only used as a cross-check. The import
    is all-or-nothing: one invalid row stops the whole import.
    """

    _name = "employee_in_house_training_import_participant"
    _description = "Import Participants of Employee In-House Training"

    training_id = fields.Many2one(
        comodel_name="employee_in_house_training",
        string="Training",
        required=True,
        help="Training activity that receives the imported participants.",
    )
    file = fields.Binary(
        string="Excel File",
        help="Excel file (.xlsx) with the employee code in column A and "
        "the employee name in column B. The first row is the title.",
    )
    filename = fields.Char(
        string="File Name",
        help="Name of the uploaded file.",
    )

    def _find_employee(self, code):
        """Find the employee of a code in the company of the activity.

        The code is matched with the identification number first and
        with the badge ID second.

        :param code: employee code taken from the sheet
        :return: ``hr.employee`` record, empty when nothing matches
        """
        self.ensure_one()
        obj_employee = self.env["hr.employee"]
        company = self.training_id.company_id
        for field_name in ["identification_id", "barcode"]:
            result = obj_employee.search(
                [(field_name, "=", code), ("company_id", "=", company.id)],
                limit=1,
            )
            if result:
                return result
        return obj_employee

    def _read_rows(self):
        """Read the data rows of the uploaded workbook.

        :return: list of ``(row number, code, name)`` tuples, empty
            rows are skipped
        """
        self.ensure_one()
        if not self.file:
            raise UserError(
                _(
                    "Context: Import participants\n"
                    "Database ID: %s\n"
                    "Problem: No file is uploaded\n"
                    "Solution: Upload an Excel file"
                )
                % (self.id)
            )
        try:
            workbook = openpyxl.load_workbook(
                io.BytesIO(base64.b64decode(self.file)),
                read_only=True,
                data_only=True,
            )
            sheet = workbook.worksheets[0]
            rows = list(sheet.iter_rows(min_row=2, max_col=2, values_only=True))
        except Exception as err:  # pylint: disable=broad-except
            raise UserError(
                _(
                    "Context: Import participants\n"
                    "Database ID: %s\n"
                    "Problem: The file cannot be read: %s\n"
                    "Solution: Upload a valid .xlsx file"
                )
                % (self.id, err)
            ) from err
        result = []
        for index, row in enumerate(rows, start=2):
            code = str(row[0]).strip() if row[0] is not None else ""
            name = str(row[1]).strip() if row[1] is not None else ""
            if code or name:
                result.append((index, code, name))
        return result

    def action_import(self):
        """Import the participants of the uploaded file.

        Every row is validated first. When any row is invalid a
        ``UserError`` lists all the problems and nothing is written.
        Employees that already take part are skipped.

        :return: client action that shows the result of the import
        """
        self.ensure_one()
        errors = []
        employees = self.env["hr.employee"]
        for index, code, name in self._read_rows():
            employee = self._find_employee(code) if code else False
            if not employee:
                errors.append(
                    _("Row %s: employee code '%s' is unknown.") % (index, code)
                )
            elif (employee.name or "").strip().casefold() != name.casefold():
                errors.append(
                    _("Row %s: name '%s' does not match employee code '%s'.")
                    % (index, name, code)
                )
            else:
                employees |= employee
        if errors:
            raise UserError(
                _(
                    "Context: Import participants\n"
                    "Database ID: %s\n"
                    "Problem: %s\n"
                    "Solution: Fix the rows and import again"
                )
                % (self.id, "; ".join(errors))
            )
        existing = self.training_id.participant_ids.mapped("employee_id")
        new_employees = employees - existing
        for employee in new_employees:
            self.env["employee_in_house_training_participant"].create(
                {"training_id": self.training_id.id, "employee_id": employee.id}
            )
        skipped = len(employees & existing)
        message = _("%s participant(s) added, %s already registered and skipped.") % (
            len(new_employees),
            skipped,
        )
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Import Participants"),
                "message": message,
                "type": "success",
                "sticky": False,
                "next": {"type": "ir.actions.act_window_close"},
            },
        }

    def _build_template_content(self):
        """Build the content of the Excel template.

        :return: bytes of an ``.xlsx`` workbook with the title row
        """
        self.ensure_one()
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.title = "Participants"
        sheet.append(["Employee Code", "Employee Name"])
        buffer = io.BytesIO()
        workbook.save(buffer)
        return buffer.getvalue()

    def action_download_template(self):
        """Generate the Excel template and return its download URL.

        :return: ``ir.actions.act_url`` that downloads the template
        """
        self.ensure_one()
        attachment = self.env["ir.attachment"].create(
            {
                "name": "participant_template.xlsx",
                "datas": base64.b64encode(self._build_template_content()),
                "res_model": self._name,
                "res_id": self.id,
                "mimetype": (
                    "application/vnd.openxmlformats-officedocument."
                    "spreadsheetml.sheet"
                ),
            }
        )
        return {
            "type": "ir.actions.act_url",
            "url": "/web/content/%s?download=true" % attachment.id,
            "target": "self",
        }
