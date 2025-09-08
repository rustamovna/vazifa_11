from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from django.contrib.auth import get_user_model

from shared.utility import chech_email_or_phone_number
from .models import CustomUser, VIA_EMAIL, VIA_PHONE


User = get_user_model()
class SignUpSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)
    auth_type = serializers.CharField(required=False, read_only=True)
    auth_status = serializers.CharField(required=False, read_only=True)
    email_phone_number = serializers.CharField(required=False)

    class Meta:
        model = CustomUser
        fields = ['id', 'auth_type', 'auth_status']

    def create(self, validated_data):
        user = super(SignUpSerializer, self).create(validated_data)
        if user.auth_type == VIA_EMAIL:
            code = user.create_verify_code(VIA_EMAIL)
        elif user.auth_type == VIA_PHONE:
            code = user.create_verify_code(VIA_PHONE)
        user.save()
        return user

    def validate(self, data):
        super(SignUpSerializer, self).validate(data)
        return self.auth_validate(data)

    @staticmethod
    def auth_validate(data):
        user_input = str(data.get('email_phone_number')).lower()
        input_type = chech_email_or_phone_number(user_input)

        if input_type == "email":
            data = {
                "email": user_input,
                "auth_type": VIA_EMAIL
            }
        elif input_type == "phone":
            data = {
                "phone_number": user_input,
                "auth_type": VIA_PHONE
            }
        else:
            raise ValidationError({
                'success': False,
                'message': "To‘g‘ri telefon raqam yoki email kiriting"
            })
        return data

    def validate_email_phone_number(self, value):
        value = value.lower()
        if value and CustomUser.objects.filter(email=value).exists():
            raise ValidationError({
                "success": False,
                "message": "Bu email allaqachon ma'lumotlar bazasida bor"
            })
        elif value and CustomUser.objects.filter(phone_number=value).exists():
            raise ValidationError({
                "success": False,
                "message": "Bu telefon raqami allaqachon ma'lumotlar bazasida bor"
            })
        return value


    def to_representation(self, instance):
        data = super(SignUpSerializer, self).to_representation(instance)
        data.update(instance.token())
        return data


class ChangeInfoUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "photo"]
        extra_kwargs = {
            "username": {"required": False},
            "email": {"required": False}
        }
        
    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Bunday username mavjud!")
        return value

    def validate(self, data):
        if "email" in data and not data["email"].endswith("@gmail.com"):
            raise serializers.ValidationError("Faqat @gmail.com emailga ruxsat berilgan")
        return data

    
    def update(self, instance, validated_data):
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()
        return instance


class PhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["photo"]

    def update(self, instance, validated_data):
        instance.photo = validated_data.get("photo", instance.photo)
        instance.save()
        return instance
