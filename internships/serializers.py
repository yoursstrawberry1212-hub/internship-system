from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import InternshipRequest


# Challenge A: Nested Student Serializer
class StudentSerializer(serializers.ModelSerializer):

    role = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = [
            'username',
            'email',
            'role',
        ]

    def get_role(self, obj):
        if obj.is_superuser:
            return 'ADMIN'
        elif obj.is_staff:
            return 'STAFF'
        return 'STUDENT'


class InternshipRequestSerializer(serializers.ModelSerializer):

    # Display student details instead of student ID
    student = StudentSerializer(read_only=True)

    class Meta:
        model = InternshipRequest

        fields = [
            'id',
            'student',
            'company_name',
            'position',
            'start_date',
            'end_date',
            'status',
            'created_at',
        ]

        read_only_fields = [
            'id',
            'student',
            'status',
            'created_at',
        ]

    # Challenge C: Date Validation
    def validate(self, attrs):

        start_date = attrs.get(
            'start_date',
            getattr(self.instance, 'start_date', None)
        )

        end_date = attrs.get(
            'end_date',
            getattr(self.instance, 'end_date', None)
        )

        if start_date and end_date and start_date >= end_date:
            raise serializers.ValidationError(
                "Start date must be earlier than end date."
            )

        return attrs
