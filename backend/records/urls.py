from django.urls import path

from .views import (
    ApplyLunchView,
    TodayReportView,
    DateRangeReportView,
    ExportExcelReportView,
    ExportPdfReportView,
)

urlpatterns = [
    path("apply/", ApplyLunchView.as_view(), name="apply-lunch"),
    path("today/", TodayReportView.as_view(), name="today-report"),
    path("report/", DateRangeReportView.as_view(), name="date-range-report"),
    path("export/excel/", ExportExcelReportView.as_view(), name="export-excel"),
    path("export/pdf/", ExportPdfReportView.as_view(), name="export-pdf"),
]
