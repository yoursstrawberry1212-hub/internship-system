
from django.contrib import admin
from .models import InternshipRequest


# Internship Request Admin
@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):

    list_display = (
        'student',
        'company_name',
        'position',
        'status',
        'created_at',
    )

    list_filter = ('status',)

    search_fields = (
        'student__username',
        'company_name',
        'position',
    )

