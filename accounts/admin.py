from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'get_full_name', 'role', 'mobile', 'state', 'district', 'block', 'sector', 'centre', 'is_active', 'is_staff')
    list_filter = ('role', 'is_active', 'is_staff', 'state', 'district')
    search_fields = ('username', 'first_name', 'last_name', 'email', 'mobile', 'employee_id')
    ordering = ('username',)

    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email', 'mobile', 'employee_id', 'designation', 'profile_image')}),
        ('Role & Jurisdiction Assignment', {
            'description': 'Assign the administrative tier and geographic/operational jurisdiction for this user.',
            'fields': ('role', 'state', 'district', 'block', 'sector', 'centre')
        }),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
