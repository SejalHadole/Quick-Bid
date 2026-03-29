from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .forms import UserRegistration
from .models import CustomUser
from django.contrib.auth.decorators import login_required
from organization.models import Organisation


# Home Page00
def home(request):
    return render(request, "home.html")


# User Registration
def registration_view(request):
    if request.method == "POST":
        form = UserRegistration(request.POST)

        if form.is_valid():
            user = form.save()
            messages.success(request, "Account Created Successfully")

            login(request, user)
            role = request.POST['role']

            if role == "vendor":
                return redirect("vendor_dashboard")

            elif role == "organization":
                Organisation.objects.create(user=user)
                return redirect("organization_dashboard")

            elif role == "controller":
                return redirect("controller_dashboard")

    else:
        form = UserRegistration()

    return render(request, "registration.html", {"form": form})


# Login View
def login_view(request):
    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:

            login(request, user)

            if user.role == "vendor":
                return redirect("vendor_dashboard")

            elif user.role == "organization":
                return redirect("organization_dashboard")

            elif user.role == "controller":
                return redirect("controller_dashboard")

        else:
            messages.error(request, "Invalid Username or Password")

    return render(request, "login.html")


# Logout View
def logout_view(request):
    logout(request)
    return redirect("login")

