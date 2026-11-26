from django.urls import path

from . import views

app_name = 'appointments'

urlpatterns = [
    path('', views.patient_dashboard, name='patient_dashboard'),
    path('doctor/', views.doctor_dashboard, name='doctor_dashboard'),
    path('book/<int:slot_id>/', views.book_appointment, name='book'),
    path('<int:pk>/cancel/', views.cancel_appointment, name='cancel'),
    path('<int:pk>/decision/', views.decide_appointment, name='decision'),
]