from django.contrib.auth.hashers import check_password

from rest_framework_simplejwt.tokens import RefreshToken, AccessToken

from rest_framework.response import Response
from rest_framework import status, filters
from rest_framework import generics
from rest_framework.generics import GenericAPIView

from .models import Employee
from .serializers import LoginSerializer, EmployeeSerializer, LogoutSerializer


class LoginView(GenericAPIView):
    serializer_class = LoginSerializer

    def post(self, request):

        serializer = self.get_serializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )
        
        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]


        try:
            employee = Employee.objects.get(email=email)

        except Employee.DoesNotExist:
            return Response(
                {"message": "Employee not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        if check_password(password, employee.password):
            
            refresh = RefreshToken()
            
            refresh["employee_id"] = employee.employee_id
            refresh["email"] = employee.email
            refresh["is_admin"] = employee.is_admin

            access = refresh.access_token
            
            response_data = {
                    "message": "Login Successful",
                    "employee_id": employee.employee_id,
                    "name": employee.name,
                    "email": employee.email,
                    "is_admin": employee.is_admin,
                    # "access-token": str(refresh.access_token),
                    "access-token": str(access),
                    "refresh-token": str(refresh)
            }
            response = Response(response_data, status = status.HTTP_200_OK)
            return response
        
        return Response(
            {"message": "Invalid Credentials"},
            status=status.HTTP_401_UNAUTHORIZED,
        )
    


class LogoutView(GenericAPIView):
    serializer_class = LogoutSerializer

    def post(self, request):

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        refresh_token = serializer.validated_data["refresh"]

        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except Exception:
            return Response(
                {"message": "Invalid or expired token"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        return Response(
            {"message": "Logout successful"},
            status = status.HTTP_200_OK
        )

    


class EmployeeListCreateView(generics.ListCreateAPIView):

    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer



class EmployeeDetailView(generics.RetrieveUpdateDestroyAPIView):

    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer

    lookup_field = 'employee_id'



