from django.shortcuts import redirect
from django.contrib.auth import logout
from django.contrib import messages
from .models import BlockedEntity
from django.urls import reverse


class BlockCheckMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        if request.user.is_authenticated:

            is_blocked = BlockedEntity.objects.filter(
                vendor__user=request.user,
                blocked=True
            ).exists() or BlockedEntity.objects.filter(
                organisation__user=request.user,
                blocked=True
            ).exists()

            if is_blocked:
                messages.error(request, "Your account has been blocked.")
                logout(request)
                return redirect(f"{reverse('home')}#login-section")

        return self.get_response(request)