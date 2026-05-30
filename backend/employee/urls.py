from django.urls import path

from .views import(
    LoginView,
    LogoutView,
    EmployeeListCreateView,
    EmployeeDetailView
)

urlpatterns = [
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('employees/', EmployeeListCreateView.as_view(), name='employee-list-create'),
         
    path('employees/<int:employee_id>/', EmployeeDetailView.as_view(), name='employee-detail'),
]