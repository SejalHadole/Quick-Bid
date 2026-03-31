from django import forms
from .models import Vendor

class VendorProfileForm(forms.ModelForm):

    class Meta:
        model = Vendor
        fields = [
            "vendor_name",
            "company_name",
            "phone",
            "email",
            "experience_years",
            "city",
            "state",
            "address"
        ]

        widgets = {
            "vendor_name": forms.TextInput(attrs={"class": "form-control"}),
            "company_name": forms.TextInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "experience_years": forms.NumberInput(attrs={"class": "form-control"}),
            "city": forms.TextInput(attrs={"class": "form-control"}),
            "state": forms.TextInput(attrs={"class": "form-control"}),
            "address": forms.Textarea(attrs={"class": "form-control"}),
        }