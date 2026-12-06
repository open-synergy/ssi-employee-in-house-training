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


class EmployeeInHouseTrainingImportQuestion(models.TransientModel):
    """Wizard that imports the question bank from an Excel file.

    Column A holds the question, columns B to E hold the options A to D,
    column F holds the optional option E and column G holds the correct
    answer (a to e, any case). The import is all-or-nothing: one invalid
    row stops the whole import and nothing is written.
    """

    _name = "employee_in_house_training_import_question"
    _description = "Import Questions of Employee In-House Training"

    training_id = fields.Many2one(
        comodel_name="employee_in_house_training",
        string="Training",
        required=True,
        help="Training activity that receives the imported questions.",
    )
    file = fields.Binary(
        string="Excel File",
        help="Excel file (.xlsx). The first row is the title. Columns: "
        "question, options A to D, optional option E, correct answer.",
    )
    filename = fields.Char(
        string="File Name",
        help="Name of the uploaded file.",
    )

    def _read_rows(self):
        """Read the data rows of the uploaded workbook.

        :return: list of ``(row number, [seven cell texts])`` tuples,
            empty rows are skipped
        """
        self.ensure_one()
        if not self.file:
            raise UserError(
                _(
                    "Context: Import questions\n"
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
            rows = list(sheet.iter_rows(min_row=2, max_col=7, values_only=True))
        except Exception as err:  # pylint: disable=broad-except
            raise UserError(
                _(
                    "Context: Import questions\n"
                    "Database ID: %s\n"
                    "Problem: The file cannot be read: %s\n"
                    "Solution: Upload a valid .xlsx file"
                )
                % (self.id, err)
            ) from err
        result = []
        for index, row in enumerate(rows, start=2):
            cells = [str(cell).strip() if cell is not None else "" for cell in row]
            cells += [""] * (7 - len(cells))
            if any(cells):
                result.append((index, cells))
        return result

    def _validate_row(self, index, cells):
        """Return the problem of one row, or an empty string.

        :param index: row number in the sheet
        :param cells: seven cell texts of the row
        :return: text that describes the problem, empty when valid
        """
        self.ensure_one()
        question, opt_a, opt_b, opt_c, opt_d, opt_e, key = cells
        key = key.lower()
        problem = ""
        if not question:
            problem = _("the question is empty")
        elif not (opt_a and opt_b and opt_c and opt_d):
            problem = _("an option from A to D is empty")
        elif key not in ("a", "b", "c", "d", "e"):
            problem = _("the correct answer '%s' is not between a and e") % key
        elif key == "e" and not opt_e:
            problem = _("the correct answer is e but option E is empty")
        if problem:
            problem = _("Row %s: %s.") % (index, problem)
        return problem

    def action_import(self):
        """Import the questions of the uploaded file.

        Every row is validated first. When any row is invalid a
        ``UserError`` lists all the problems and nothing is written. A
        training that already has answers refuses the import. New
        questions are placed after the existing ones.

        :return: client action that shows the result of the import
        """
        self.ensure_one()
        if self.training_id._has_answer():
            raise UserError(
                _(
                    "Context: Import questions\n"
                    "Database ID: %s\n"
                    "Problem: The training already has answers\n"
                    "Solution: The question bank is locked, it cannot be "
                    "changed anymore"
                )
                % (self.id)
            )
        rows = self._read_rows()
        errors = []
        for index, cells in rows:
            problem = self._validate_row(index, cells)
            if problem:
                errors.append(problem)
        if errors:
            raise UserError(
                _(
                    "Context: Import questions\n"
                    "Database ID: %s\n"
                    "Problem: %s\n"
                    "Solution: Fix the rows and import again"
                )
                % (self.id, " ".join(errors))
            )
        sequence = max(self.training_id.question_ids.mapped("sequence") or [0])
        obj_question = self.env["employee_in_house_training_question"]
        for _index, cells in rows:
            sequence += 10
            obj_question.create(
                {
                    "training_id": self.training_id.id,
                    "sequence": sequence,
                    "question": cells[0],
                    "option_a": cells[1],
                    "option_b": cells[2],
                    "option_c": cells[3],
                    "option_d": cells[4],
                    "option_e": cells[5] or False,
                    "correct_answer": cells[6].lower(),
                }
            )
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Import Questions"),
                "message": _("%s question(s) added.") % len(rows),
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
        sheet.title = "Questions"
        sheet.append(
            [
                "Question",
                "Option A",
                "Option B",
                "Option C",
                "Option D",
                "Option E",
                "Correct Answer",
            ]
        )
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
                "name": "question_template.xlsx",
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
