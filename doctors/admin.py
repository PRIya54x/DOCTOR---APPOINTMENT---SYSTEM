from django.contrib import admin

from .models import AvailableSlot, DoctorProfile, Specialization


class AvailableSlotInline(admin.TabularInline):
    model = AvailableSlot
    extra = 1
    fields = ('start_at', 'end_at')
    ordering = ('start_at',)


@admin.register(Specialization)
class SpecializationAdmin(admin.ModelAdmin):
    search_fields = ('name',)
    ordering = ('name',)
    list_display = ('name', 'description')


@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'specialization', 'consultation_fee', 'years_experience', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'specialization')
    search_fields = ('user__first_name', 'user__last_name', 'user__username', 'user__email')
    list_editable = ('is_approved', 'consultation_fee')
    readonly_fields = ('created_at',)
    autocomplete_fields = ('user', 'specialization')
    inlines = (AvailableSlotInline,)
    fieldsets = (
        ('Doctor account', {'fields': ('user', 'specialization', 'is_approved')}),
        ('Professional details', {'fields': ('bio', 'qualifications', 'years_experience', 'consultation_fee', 'clinic_address')}),
        ('Metadata', {'fields': ('created_at',)}),
    )


@admin.register(AvailableSlot)
class AvailableSlotAdmin(admin.ModelAdmin):
    list_display = ('doctor', 'start_at', 'end_at', 'created_at')
    list_filter = ('doctor__specialization', 'doctor')
    search_fields = ('doctor__user__first_name', 'doctor__user__last_name', 'doctor__user__username')
    autocomplete_fields = ('doctor',)
    ordering = ('start_at',)
