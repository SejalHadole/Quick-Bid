from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [

    path("create/", views.create_tender, name="create_tender"),
    path("edit/", views.edit_tender, name="edit_tender"),
    path("tenders/", views.tender_list, name="tenders_list"),
    path("tender/<int:tender_id>/", views.tender_detail, name="tender_detail"),
    path('extend-deadline/<int:tender_id>/', views.extend_deadline, name='extend_deadline'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)