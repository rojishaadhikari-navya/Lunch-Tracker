from datetime import date

from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from rest_framework import filters

from .models import Category
from .serializers import CategorySerializer
from .services import ensure_default_categories


class CategoryListView(GenericAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'food_option']

    def get(self, request):
        ensure_default_categories()
        today = date.today()
        day_number = today.weekday()

        # Monday = 0
        # Thursday = 3

        if day_number in [0, 3]:
            base_queryset = Category.objects.all()

        else:

            base_queryset = Category.objects.exclude(
                food_option="Non-Veg"
            )

        categories = self.filter_queryset(base_queryset)
        serializer = CategorySerializer(categories, many=True)

        return Response(serializer.data)