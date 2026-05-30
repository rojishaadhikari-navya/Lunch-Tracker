from rest_framework import serializers
from django.contrib.auth.hashers import make_password
from .models import Employee


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True)



class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField(required=True)



class EmployeeSerializer(serializers.ModelSerializer):

    class Meta:
        model = Employee
        fields = '__all__'

        extra_kwargs = {
                'password': {'write_only': True}
        }
        
    def create(self, validated_data):
        validated_data['password'] = make_password(
            validated_data['password']
        )
        return super().create(validated_data)

    def update(self, instance, validated_data):
        password = validated_data.get('password')
        if password:
            validated_data['password'] = make_password(password)
        return super().update(instance, validated_data)
