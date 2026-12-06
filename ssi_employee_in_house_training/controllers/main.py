# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, http
from odoo.http import request


class InHouseTrainingAttendanceController(http.Controller):
    """HTTP controller that receives the attendance QR code scans."""

    @http.route(
        "/in_house_training/attend/<string:token>",
        type="http",
        auth="user",
        methods=["GET"],
    )
    def attend(self, token, **kwargs):
        """Record the attendance of the logged in user for a QR token.

        The day is found with elevated rights, but the checks and the
        writes are done by the model method with the identity of the
        current user.

        :param token: random token of the training day
        :return: HTML page that shows the result of the scan
        """
        day = (
            request.env["employee_in_house_training_day"]
            .sudo()
            .search([("qr_token", "=", token)], limit=1)
        )
        if day:
            result = day.process_attendance(request.env.user)
        else:
            result = {
                "status": "rejected",
                "message": _("This QR code is unknown."),
                "training": False,
                "date": False,
            }
        return request.render(
            "ssi_employee_in_house_training.attendance_result",
            {"result": result},
        )
