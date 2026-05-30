from rest_framework.exceptions import AuthenticationFailed, PermissionDenied
from .models import Employee

import jwt

from django.conf import settings
from rest_framework.exceptions import (
    AuthenticationFailed,
    PermissionDenied
)
from .models import Employee


def require_admin(request):

    auth_header = request.headers.get("Authorization")

    if not auth_header:
        raise AuthenticationFailed(
            "Authorization header missing."
        )

    try:
        token = auth_header.split(" ")[1]

        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=["HS256"]
        )

        employee_id = payload.get("employee_id")

        if not employee_id:
            raise AuthenticationFailed(
                "Employee ID missing in token."
            )

        employee = Employee.objects.get(
            employee_id=employee_id
        )

    except jwt.ExpiredSignatureError:
        raise AuthenticationFailed("Token expired.")

    except jwt.InvalidTokenError:
        raise AuthenticationFailed("Invalid token.")

    except Employee.DoesNotExist:
        raise AuthenticationFailed("Employee not found.")

    if not employee.is_admin:
        raise PermissionDenied(
            "Admin access required."
        )

    return employee

'''
def require_admin(request):
    employee_id = request.query_params.get("employee_id")
    if not employee_id:
        raise AuthenticationFailed("X-Employee-Id query is required.")

    try:
        employee = Employee.objects.get(pk=employee_id)
    except (Employee.DoesNotExist, ValueError, TypeError):
        raise AuthenticationFailed("Invalid employee session.")

    if not employee.is_admin:
        raise PermissionDenied("Admin access required.")

    return employee


from rest_framework.exceptions import PermissionDenied

def require_admin(request):
    user = request.user

    if not user or not user.is_authenticated:
        raise PermissionDenied("Authentication required.")

    try:
        employee = user.employee
    except:
        raise PermissionDenied("Employee profile not found.")

    if not employee.is_admin:
        raise PermissionDenied("Admin access required.")

    return employee
'''