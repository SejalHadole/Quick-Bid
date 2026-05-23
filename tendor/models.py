from django.db import models
from organization.models import Organisation
from vendor.models import Vendor
from django.utils.timezone import now


# ✅ Move CATEGORY_CHOICES here (GLOBAL)
CATEGORY_CHOICES = [
    ('CONSTRUCTION', 'Construction'),
    ('FURNITURE', 'Furniture'),
    ('ELECTRONICS', 'Electronics'),
    ('COMPUTERS', 'Computers'),
    ('IT_SERVICES', 'IT Services'),
    ('CIVIL_WORK', 'Civil Work'),
    ('MECHANICAL', 'Mechanical'),
    ('ELECTRICAL', 'Electrical'),
    ('OFFICE_SUPPLIES', 'Office Supplies'),
    ('SECURITY', 'Security'),
    ('CLEANING', 'Cleaning'),
    ('TRANSPORT', 'Transport'),
    ('MEDICAL', 'Medical'),
    ('EDUCATION', 'Education'),
    ('AGRICULTURE', 'Agriculture'),
    ('FOOD_SUPPLY', 'Food Supply'),
    ('CONSULTANCY', 'Consultancy'),
    ('SOFTWARE', 'Software'),
    ('HARDWARE', 'Hardware'),
    ('OTHER', 'Other'),
]


class Tender(models.Model):

    STATUS_CHOICES = (
        ('OPEN', 'Open'),
        ('CLOSED', 'Closed'),
        ('EVALUATING', 'Evaluating'),
        ('AWARDED', 'Awarded'),
        ('CANCELLED', 'Cancelled'),
    )

    organisation = models.ForeignKey(
        Organisation,
        on_delete=models.CASCADE,
        related_name="tenders"
    )

    title = models.CharField(max_length=255)

    description = models.TextField()

    # ✅ Optional improvement: link choices (recommended)
    category = models.CharField(
        max_length=200,
        choices=CATEGORY_CHOICES
    )
    other_category = models.CharField(
        max_length=200,
        null=True,
        blank=True
    )


    quantity = models.IntegerField(null=True, blank=True)

    requirement_document = models.FileField(
        upload_to='tender_documents/',
        null=True,
        blank=True
    )

    street = models.CharField(max_length=255)

    town = models.CharField(max_length=100)

    city = models.CharField(max_length=100)

    state = models.CharField(max_length=100)

    country = models.CharField(max_length=100, default="India")

    pincode = models.CharField(max_length=6, default="000000")

    tender_open_date = models.DateTimeField()

    submission_deadline = models.DateTimeField()

    expected_delivery = models.DateTimeField(null=True)

    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='OPEN'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def is_expired(self):
        return self.submission_deadline < now()

    def _str_(self):
        return self.title


class Bid(models.Model):

    BID_STATUS = (
        ('SUBMITTED', 'Submitted'),
        ('EVALUATED', 'Evaluated'),
        ('WINNER', 'Winner'),
        ('REJECTED', 'Rejected'),
    )

    tender = models.ForeignKey(
        Tender,
        on_delete=models.CASCADE,
        related_name="bids"
    )

    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE,
        related_name="bids"
    )

    bid_price = models.DecimalField(max_digits=12, decimal_places=2)

    completion_time_days = models.IntegerField()

    proposal_description = models.TextField()

    experience_years = models.CharField(max_length=50, null=True, blank=True)

    bid_status = models.CharField(
        max_length=15,
        choices=BID_STATUS,
        default='SUBMITTED'
    )

    submitted_at = models.DateTimeField(auto_now_add=True)

    def _str_(self):
        return f"{self.vendor} - {self.tender}"


class TenderAward(models.Model):

    tender = models.OneToOneField(
        Tender,
        on_delete=models.CASCADE,
        related_name="award"
    )

    winning_bid = models.ForeignKey(
        Bid,
        on_delete=models.CASCADE
    )

    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE
    )

    award_amount = models.DecimalField(max_digits=12, decimal_places=2)

    evaluation_summary = models.TextField(blank=True)

    awarded_at = models.DateTimeField(auto_now_add=True)

    def _str_(self):
        return f"Award for {self.tender}"