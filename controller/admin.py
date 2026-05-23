from django.contrib import admin
from .models import Controller, Complaint, BlockedEntity
from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()

class ControllerAdminForm(forms.ModelForm):
    # Directly take user fields
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = Controller
        fields = ['username', 'password', 'controller_type']

    def save(self, commit=True):
        # Create user with hashed password
        username = self.cleaned_data['username']
        password = self.cleaned_data['password']

        user = User.objects.create_user(username=username, password=password, role='controller')

        controller = super().save(commit=False)
        controller.user = user

        if commit:
            controller.save()
        return controller

@admin.register(Controller)
class ControllerAdmin(admin.ModelAdmin):
    form = ControllerAdminForm
    list_display = ('user', 'controller_type')
admin.site.register(Complaint)
admin.site.register(BlockedEntity)
