from django.contrib import admin

from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'patient', 'doctor_name', 'appointment_time', 'consultation_fee', 'status', 'created_at')
    list_filter = ('status', 'slot__doctor__specialization', 'slot__start_at')
    search_fields = (
        'patient__username',
        'patient__first_name',
        'patient__last_name',
        'patient__email',
        'slot__doctor__user__first_name',
        'slot__doctor__user__last_name',
        'slot__doctor__user__username',
    )
    readonly_fields = ('created_at', 'updated_at')
    autocomplete_fields = ('patient', 'slot')
    list_select_related = ('patient', 'slot__doctor__user', 'slot__doctor__specialization')
    ordering = ('-created_at',)
    fieldsets = (
        ('Appointment', {'fields': ('patient', 'slot', 'status', 'reason')}),
        ('Metadata', {'fields': ('created_at', 'updated_at')}),
    )

    @admin.display(description='Doctor')
    def doctor_name(self, obj):
        return obj.slot.doctor

    @admin.display(description='Appointment time', ordering='slot__start_at')
    def appointment_time(self, obj):
        return obj.slot.start_at

    @admin.display(description='Charge', ordering='slot__doctor__consultation_fee')
    def consultation_fee(self, obj):
        return obj.slot.doctor.consultation_fee
