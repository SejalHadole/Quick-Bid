from django.urls import path
from . import views

urlpatterns = [
    path('dashboard', views.organization_dashboard, name='organization_dashboard'),
    path('profile/', views.organisation_profile, name='organisation_profile'),
    path('profile/edit/', views.edit_organisation_profile, name='edit_organisation_profile'),
]