from django.urls import path
from . import views


urlpatterns = [
    path('dashboard/', views.controller_dashboard, name="controller_dashboard"),
]