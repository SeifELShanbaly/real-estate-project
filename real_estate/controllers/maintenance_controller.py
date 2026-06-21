import io
import xlsxwriter
from odoo import http
from odoo.http import request, content_disposition


class LeaseExcelController(http.Controller):
    @http.route(
        "/real_estate/lease/excel_export/<int:lease_id>", type="http", auth="user"
    )
    def lease_excel_export(self, lease_id, **kwargs):
        """Export lease details with maintenance requests to Excel"""
        lease_obj = request.env["real_estate.lease"].browse(lease_id)

        if not lease_obj.exists():
            return request.not_found()

        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {"in_memory": True})
        worksheet = workbook.add_worksheet("Lease Report")

        # Formats
        header_format = workbook.add_format(
            {
                "bold": True,
                "bg_color": "#4472C4",
                "font_color": "white",
                "border": 1,
                "align": "center",
                "valign": "vcenter",
            }
        )
        title_format = workbook.add_format(
            {
                "bold": True,
                "font_size": 14,
            }
        )
        label_format = workbook.add_format(
            {"bold": True, "bg_color": "#F2F2F2", "border": 1}
        )
        data_format = workbook.add_format({"border": 1})
        date_format = workbook.add_format({"num_format": "yyyy-mm-dd", "border": 1})

        # Column widths
        worksheet.set_column("A:A", 25)
        worksheet.set_column("B:E", 20)

        row = 0
        worksheet.write(row, 0, f"Lease Report: {lease_obj.name}", title_format)
        row += 2

        # Lease Table
        worksheet.write(row, 0, "LEASE DETAILS", header_format)
        worksheet.merge_range(row, 1, row, 3, "", header_format)
        row += 1

        headers = ["Property", "Tenant", "Start Date", "End Date"]
        for col, header in enumerate(headers):
            worksheet.write(row, col, header, header_format)
        row += 1

        worksheet.write(row, 0, lease_obj.property_id.name or "", data_format)
        worksheet.write(row, 1, lease_obj.tenant_id.name or "", data_format)
        worksheet.write(row, 2, lease_obj.start_date, date_format)
        worksheet.write(row, 3, lease_obj.end_date, date_format)
        row += 2

        # Maintenance Table
        maintenance_ids = request.env["maintenance.request"].search(
            [("lease_id", "=", lease_obj.id)]
        )

        if maintenance_ids:
            worksheet.write(row, 0, "MAINTENANCE REQUESTS", header_format)
            worksheet.merge_range(row, 1, row, 2, "", header_format)
            row += 1

            m_headers = ["Issue Type", "Urgency", "Assigned To"]
            for col, header in enumerate(m_headers):
                worksheet.write(row, col, header, header_format)
            row += 1

            for m in maintenance_ids:
                worksheet.write(
                    row,
                    0,
                    dict(m._fields["issue_type"].selection).get(m.issue_type, ""),
                    data_format,
                )
                worksheet.write(
                    row,
                    1,
                    dict(m._fields["urgency"].selection).get(m.urgency, ""),
                    data_format,
                )
                worksheet.write(row, 2, m.assigned_to.name or "", data_format)
                row += 1

        workbook.close()
        output.seek(0)
        filename = f"Lease_{lease_obj.name.replace(' ', '_')}.xlsx"

        return request.make_response(
            output.read(),
            headers=[
                (
                    "Content-Type",
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                ),
                ("Content-Disposition", content_disposition(filename)),
            ],
        )
