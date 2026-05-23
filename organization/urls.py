from django.urls import path
from . import views

urlpatterns = [
    path('dashboard', views.organization_dashboard, name='organization_dashboard'),
    path('profile/', views.organisation_profile, name='organisation_profile'),
    path('profile/edit/', views.edit_organisation_profile, name='edit_organisation_profile'),
    path('submit-complaint/<int:tender_id>/', views.create_complaint, name='create_complaint'),
    path('tender/<int:tender_id>/result/', views.bid_result, name='bid_result'),
path("complaints/", views.organisation_complaints, name="organisation_complaints"),
]