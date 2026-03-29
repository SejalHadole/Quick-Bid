from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser


class UserRegistration(UserCreationForm):

    class Meta:
        model = CustomUser
        fields = [
            'first_name',
            'last_name',
            'username',
            'email',
            'role',
            'password1',
            'password2'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Roles for Quick Bid System
        self.fields['role'].choices = [
            ('vendor', 'Vendor'),
            ('organization', 'Organization'),
        ]