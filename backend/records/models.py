from django.db import models
from employee.models import Employee
from category.models import Category

class DailyMealRecord(models.Model):
    application_id = models.AutoField(primary_key=True)

    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE
    )

    application_date = models.DateField()

    food_option = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        default=None
    )

    remarks = models.CharField(
        max_length=255,
        null=True,
        blank=True
    )

    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [["employee", "application_date"]]

    def __str__(self):
        return f"{self.employee.name}-{self.application_date}"