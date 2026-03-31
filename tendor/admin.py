from django.contrib import admin
from .models import Tender, TenderAward, Bid

# Register your models here.
admin.site.register(Tender)
admin.site.register(TenderAward)
admin.site.register(Bid)

