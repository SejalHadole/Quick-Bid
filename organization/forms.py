from django import forms
from .models import Organisation
from controller.models import Complaint


class OrganisationForm(forms.ModelForm):
    class Meta:
        model = Organisation
        fields = ['organisation_name', 'organisation_type', 'phone', 'address', 'department', 'state']


class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['reason', 'proof']

        widgets = {
            'reason': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe your issue clearly...',
                'rows': 4
            }),
        }
