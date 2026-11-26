from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from doctors.models import DoctorProfile

from .models import User


class DoctorProfileInline(admin.StackedInline):
    model = DoctorProfile
    can_delete = False
    extra = 0
    fk_name = 'user'
    fields = ('specialization', 'bio', 'qualifications', 'years_experience', 'consultation_fee', 'clinic_address', 'is_approved')
    verbose_name_plural = 'Doctor profile'

    def get_extra(self, request, obj=None, **kwargs):
        if obj and not hasattr(obj, 'doctor_profile'):
            return 1
        return 0


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (('Account role', {'fields': ('role',)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (('Account role', {'fields': ('role',)}),)
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff', 'is_active')
    list_filter = ('role', 'is_staff', 'is_active')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    inlines = (DoctorProfileInline,)

    def get_inline_instances(self, request, obj=None):
        if obj is None or obj.role != User.Role.DOCTOR:
            return []
        return super().get_inline_instances(request, obj)
