from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('otp/', views.otp, name='otp'),
    path('success/', views.success, name='success'),
]
