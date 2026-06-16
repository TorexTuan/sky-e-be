from rest_framework import serializers
from users.models import User
import phonenumbers
from django.utils.translation import gettext_lazy as _


class RegisterSerializer(serializers.ModelSerializer):
    confirm_password = serializers.CharField(write_only=True)
    confirm_terms_and_conditions = serializers.BooleanField(write_only=True)

    class Meta:
        model = User
        fields = (
            "id",
            "full_name",
            "email",
            "phone",
            "password",
            "confirm_password",
            "confirm_terms_and_conditions",
        )
        extra_kwargs = {
            "password": {"write_only": True},
            "confirm_password": {"write_only": True},
            "confirm_terms_and_conditions": {"write_only": True},
        }

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError(_("email_in_use"))
        return value

    def validate_phone(self, value):
        try:
            parsed_phone = phonenumbers.parse(value, None)
            if not phonenumbers.is_valid_number(parsed_phone):
                raise serializers.ValidationError(_("invalid_phone_number"))
        except phonenumbers.NumberParseException:
            raise serializers.ValidationError(_("invalid_phone_number_format"))

        if User.objects.filter(phone=value).exists():
            raise serializers.ValidationError(_("phone_in_use"))

        return value

    def validate_password(self, value):
        has_digit = any(char.isdigit() for char in value)
        has_lower_char = any(char.islower() for char in value)
        has_upper_char = any(char.isupper() for char in value)
        has_special_char = any(not char.isalnum() for char in value)
        if (
            len(value) < 8
            or not has_digit
            or not has_lower_char
            or not has_upper_char
            or not has_special_char
        ):
            raise serializers.ValidationError(_("ensure_valid_password"))

        return value

    def validate_confirm_password(self, value):
        password = self.initial_data.get("password")
        if value != password:
            raise serializers.ValidationError(_("passwords_do_not_match"))
        return value

    def validate_confirm_terms_and_conditions(self, value):
        if not value:
            raise serializers.ValidationError(_("terms_not_confirmed"))
        return value

    def create(self, validated_data):
        validated_data.pop("confirm_password", None)
        validated_data.pop("confirm_terms_and_conditions", None)
        user = User.objects.create_user(**validated_data)
        return user
