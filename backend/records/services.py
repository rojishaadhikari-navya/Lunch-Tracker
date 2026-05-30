from datetime import date, datetime, timedelta
from io import BytesIO

from django.http import HttpResponse
from openpyxl import Workbook
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle

from employee.models import Employee

from .models import DailyMealRecord

NO_LUNCH = "No Lunch"
REPORT_HEADERS = ["SN", "Date", "Employee", "Remarks"]


def build_daily_report(report_date):
    employees = Employee.objects.filter(created_at__date__lte=report_date).order_by("name")
    records = {
        record.employee_id: record
        for record in DailyMealRecord.objects.filter(
            application_date=report_date
        ).select_related("employee", "food_option")
    }

    rows = []
    for sn, employee in enumerate(employees, start=1):
        record = records.get(employee.employee_id)
        meal = record.food_option.food_option if record and record.food_option else NO_LUNCH
        rows.append(
            {
                "sn": sn,
                "date": report_date.isoformat(),
                "employee": employee.name,
                "remarks": meal,
            }
        )
    return rows


def build_date_range_report(start_date, end_date):
    rows = []
    current = start_date
    while current <= end_date:
        rows.extend(build_daily_report(current))
        current += timedelta(days=1)
    return rows


def parse_report_dates(request, required=False):
    report_date = request.query_params.get("date")
    start_date = request.query_params.get("start_date")
    end_date = request.query_params.get("end_date")

    today = date.today()

    if report_date:
        try:
            parsed = datetime.strptime(report_date, "%Y-%m-%d").date()
        except ValueError as exc:
            raise ValueError("Invalid date format. Use YYYY-MM-DD.") from exc
        
        if parsed > today:
            raise ValueError("The requested date cannot be in the future.")
        
        return parsed, parsed

    if start_date and end_date:
        try:
            parsed_start = datetime.strptime(start_date, "%Y-%m-%d").date()
            parsed_end = datetime.strptime(end_date, "%Y-%m-%d").date()
        except ValueError as exc:
            raise ValueError("Invalid date format. Use YYYY-MM-DD.") from exc
        if parsed_start > parsed_end:
            raise ValueError("start_date cannot be after end_date.")
        if parsed_end > today:
            raise ValueError("The end date cannot be set to a future date.")
        return parsed_start, parsed_end

    if required:
        raise ValueError("Provide date or both start_date and end_date.")

    return today, today


def export_rows_to_excel(rows, filename):
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Lunch Report"
    worksheet.append(REPORT_HEADERS)
    for row in rows:
        worksheet.append([row["sn"], row["date"], row["employee"], row["remarks"]])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    workbook.save(response)
    return response


def export_rows_to_pdf(rows, filename):
    buffer = BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=letter)
    table_data = [REPORT_HEADERS] + [
        [row["sn"], row["date"], row["employee"], row["remarks"]] for row in rows
    ]
    table = Table(table_data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4472C4")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ]
        )
    )
    document.build([table])
    response = HttpResponse(buffer.getvalue(), content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response
