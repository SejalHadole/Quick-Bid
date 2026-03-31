from django import forms
from .models import Organisation


class OrganisationForm(forms.ModelForm):
    class Meta:
        model = Organisation
        fields = ['organisation_name', 'organisation_type', 'phone', 'address', 'department']