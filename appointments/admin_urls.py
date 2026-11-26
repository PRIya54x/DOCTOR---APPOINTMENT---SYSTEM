from django.urls import path

from doctors.views import add_doctor, manage_doctor_availability
from .views import admin_cancel_appointment, admin_dashboard, admin_remove_doctor

app_name = 'admin_portal'

urlpatterns = [
    path('', admin_dashboard, name='dashboard'),
    path('appointments/<int:pk>/cancel/', admin_cancel_appointment, name='cancel_appointment'),
    path('doctors/add/', add_doctor, name='add_doctor'),
    path('doctors/<int:pk>/remove/', admin_remove_doctor, name='remove_doctor'),
    path('doctors/<int:pk>/availability/', manage_doctor_availability, name='doctor_availability'),
]
