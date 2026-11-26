from django.urls import path

from . import views

app_name = 'doctors'

urlpatterns = [
    path('', views.doctor_list, name='list'),
    path('profile/', views.manage_profile, name='profile'),
    path('availability/', views.manage_slots, name='slots'),
    path('<int:pk>/', views.doctor_detail, name='detail'),
]