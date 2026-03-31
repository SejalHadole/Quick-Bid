from django.urls import path
from . import views

urlpatterns = [

    path("create/", views.create_tender, name="create_tender"),
    path("edit/", views.edit_tender, name="edit_tender"),
    path("tenders/", views.tender_list, name="tenders_list"),
    path("tender/<int:tender_id>/", views.tender_detail, name="tender_detail"),
]