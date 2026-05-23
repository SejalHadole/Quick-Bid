from django.db import models
from django.conf import settings


class Vendor(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="vendor"
    )

    vendor_name = models.CharField(max_length=255)

    company_name = models.CharField(max_length=255)

    experience_years = models.CharField(max_length=50, null=True, blank=True)

    rating = models.FloatField(default=0)

    phone = models.CharField(max_length=10)

    email = models.EmailField()

    city = models.CharField(max_length=100)

    state = models.CharField(max_length=100)

    address = models.TextField()

    profile_completed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.company_name


from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_vendor_profile(sender, instance, created, **kwargs):
    if created and instance.role == "vendor":
        Vendor.objects.create(user=instance)



