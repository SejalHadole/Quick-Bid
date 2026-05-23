from django.db import models
from django.conf import settings


class Organisation(models.Model):

    ORGANISATION_TYPES = (
        ('STATE', 'State'),
        ('CENTRAL', 'Central'),
        ('PRIVATE', 'Private'),
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="organisation"
    )

    organisation_name = models.CharField(max_length=255)

    organisation_type = models.CharField(
        max_length=10,
        choices=ORGANISATION_TYPES
    )

    department = models.CharField(max_length=255)

    contact_person = models.CharField(max_length=255)

    phone = models.CharField(max_length=10)

    state = models.CharField(max_length=100)

    city = models.CharField(max_length=100)

    address = models.TextField()

    profile_completed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def update_completion_status(self):
        self.profile_completed = bool(self.organisation_name and self.organisation_type and
                                      self.address and self.department)

    def __str__(self):
        return self.organisation_name