from django.db import models
from django.conf import settings
from vendor.models import Vendor
from organization.models import Organisation


# ✅ Controller Model (IMPORTANT)
class Controller(models.Model):

    TYPE_CHOICES = (
        ('STATE', 'State'),
        ('CENTRAL', 'Central'),
        ('PRIVATE', 'Private'),
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="controller"
    )

    controller_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    state = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.user.username} - {self.controller_type}"


# ✅ Complaint Model
class Complaint(models.Model):

    TYPE_CHOICES = (
        ('vendor', 'Vendor'),
        ('organisation', 'Organisation'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    vendor = models.ForeignKey(Vendor, null=True, blank=True, on_delete=models.CASCADE)
    organisation = models.ForeignKey(Organisation, null=True, blank=True, on_delete=models.CASCADE)

    complaint_type = models.CharField(max_length=20, choices=TYPE_CHOICES)

    reason = models.TextField()
    proof = models.FileField(upload_to='complaints/', null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Complaint {self.id}"


# ✅ Block Model
class BlockedEntity(models.Model):

    vendor = models.ForeignKey(Vendor, null=True, blank=True, on_delete=models.CASCADE)
    organisation = models.ForeignKey(Organisation, null=True, blank=True, on_delete=models.CASCADE)

    blocked = models.BooleanField(default=True)
    blocked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return "Blocked Entity"