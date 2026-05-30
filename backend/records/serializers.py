from rest_framework import serializers

from .models import DailyMealRecord


class DailyMealRecordSerializer(serializers.ModelSerializer):
    employee = serializers.SlugRelatedField(
        slug_field='name', 
        queryset=DailyMealRecord._meta.get_field('employee').related_model.objects.all()
    )
    
    class Meta:
        model = DailyMealRecord
        fields = [
            "application_id",
            "employee",
            "application_date",
            "food_option",
            "remarks",
            "applied_at",
        ]
        read_only_fields = ["application_id", "applied_at"]
