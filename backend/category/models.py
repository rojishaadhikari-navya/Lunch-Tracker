from django.db import models


class Category(models.Model):
    category_id = models.AutoField(primary_key=True)
    food_option = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.food_option