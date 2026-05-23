from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.vendor_dashboard, name="vendor_dashboard"),
    path('apply/<int:tender_id>/', views.apply_bid, name='apply_bid'),
    path('my-bids/', views.my_bids, name='my_bids'),

    # Vendor Profile
    path('profile/', views.vendor_profile, name='vendor_profile'),

    # Edit Profile
    path('profile/edit/', views.edit_vendor_profile, name='edit_vendor_profile'),
    path('tenders/', views.view_tenders, name='view_tenders'),

    path('change-password/', views.change_password, name='change_password'),
    path("complaint/<int:tender_id>/", views.raise_complaint, name="raise_complaint"),
path("tender/<int:tender_id>/", views.tender_detail, name="tender_detail"),
]
