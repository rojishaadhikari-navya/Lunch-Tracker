from .models import Category


def ensure_default_categories():
    for name in ("Veg", "Non-Veg", "No Lunch"):
        Category.objects.get_or_create(food_option=name)
