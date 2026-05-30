from datetime import datetime

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from category.models import Category
from employee.models import Employee
from employee.permissions import require_admin

from .models import DailyMealRecord

from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

from .serializers import DailyMealRecordSerializer
from .services import (
    build_date_range_report,
    build_daily_report,
    export_rows_to_excel,
    export_rows_to_pdf,
    parse_report_dates,
)


class ApplyLunchView(APIView):

    @extend_schema(
        request=DailyMealRecordSerializer,
        responses={201: DailyMealRecordSerializer}
    )
    def post(self, request):

        serializer = DailyMealRecordSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


        validated_data = serializer.validated_data
        employee_obj = validated_data.get("employee")    
        category_obj = validated_data.get("food_option")   
        date_obj = validated_data.get("application_date")

        if DailyMealRecord.objects.filter(
            employee=employee_obj,
            application_date=date_obj,
        ).exists():
            return Response(
                {"message": "Lunch already applied for this date. Changes are not allowed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if category_obj.food_option == "Non-Veg" and date_obj.weekday() not in [0, 3]:
            return Response(
                {"message": "Non-veg is available only on Monday and Thursday."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    


class TodayReportView(APIView):
    serializer_class = DailyMealRecordSerializer

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='employee_id', 
                type=OpenApiTypes.INT, 
                location=OpenApiParameter.QUERY, 
                description="Admin Employee ID header required for authorization",
                required=True
            )
        ]
    )

    def get(self, request):
        # require_admin(request)
        rows = build_daily_report(datetime.now().date())
        return Response(rows)



class DateRangeReportView(APIView):
    serializer_class = DailyMealRecordSerializer

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='start_date',
                type=OpenApiTypes.DATE,
                location=OpenApiParameter.QUERY,
                required=True,
                description="The start date for the report (YYYY-MM-DD)"
            ),
            OpenApiParameter(
                name='end_date',
                type=OpenApiTypes.DATE,
                location=OpenApiParameter.QUERY,
                required=True,
                description="The end date for the report (YYYY-MM-DD)"
            ),

            OpenApiParameter(
                name='employee_id',
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                required=True,
                description="The ID of the employee requesting the report must be an admin"
            ),
        ]
    )

    def get(self, request):
        # require_admin(request)
        try:
            start_date, end_date = parse_report_dates(request, required=True)
        except ValueError as exc:
            return Response({"message": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(build_date_range_report(start_date, end_date))



class ExportExcelReportView(APIView):
    serializer_class = DailyMealRecordSerializer

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='start_date',
                type=OpenApiTypes.DATE,
                location=OpenApiParameter.QUERY, # Query parameter (?start_date=YYYY-MM-DD)
                required=True,
                description="The start date for the excel report filter"
            ),
            OpenApiParameter(
                name='end_date',
                type=OpenApiTypes.DATE,
                location=OpenApiParameter.QUERY, # Query parameter (&end_date=YYYY-MM-DD)
                required=True,
                description="The end date for the excel report filter"
            ),
            OpenApiParameter(
                name='employee_id', 
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY, 
                required=True,
                description="Admin Employee ID required for authorization"
            ),
        ]
    )

    def get(self, request):
        # require_admin(request)
        try:
            start_date, end_date = parse_report_dates(request)
        except ValueError as exc:
            return Response({"message": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        rows = build_date_range_report(start_date, end_date)
        filename = f"lunch_report_{start_date}_{end_date}.xlsx"
        return export_rows_to_excel(rows, filename)


class ExportPdfReportView(APIView):
    serializer_class = DailyMealRecordSerializer

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='start_date',
                type=OpenApiTypes.DATE,
                location=OpenApiParameter.QUERY, # Query parameter (?start_date=YYYY-MM-DD)
                required=True,
                description="The start date for the excel report filter"
            ),
            OpenApiParameter(
                name='end_date',
                type=OpenApiTypes.DATE,
                location=OpenApiParameter.QUERY, # Query parameter (&end_date=YYYY-MM-DD)
                required=True,
                description="The end date for the excel report filter"
            ),
            OpenApiParameter(
                name='employee_id', 
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                required=True,
                description="Admin Employee ID required for authorization"
            ),
        ]
    )

    def get(self, request):
        # require_admin(request)
        try:
            start_date, end_date = parse_report_dates(request)
        except ValueError as exc:
            return Response({"message": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        rows = build_date_range_report(start_date, end_date)
        filename = f"lunch_report_{start_date}_{end_date}.pdf"
        return export_rows_to_pdf(rows, filename)
