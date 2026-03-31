from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .forms import UserRegistration
from .models import CustomUser
from django.contrib.auth.decorators import login_required
from organization.models import Organisation


# 🏠 Home Page
def home(request):
    return render(request, "home.html")


# 📝 User Registration
def registration_view(request):
    if request.method == "POST":
        form = UserRegistration(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            role = user.role.upper()   # 🔥 IMPORTANT FIX

            # ROLE BASED REDIRECT AFTER REGISTER
            if role == "VENDOR":
                messages.success(request, "Vendor account created!")
                return redirect("vendor_dashboard")

            elif role == "ORGANIZATION":
                # Create organisation automatically if not exists
                Organisation.objects.get_or_create(user=user)
                messages.success(request, "Organization account created!")
                return redirect("organization_dashboard")

            elif role == "CONTROLLER":
                messages.success(request, "Controller account created!")
                return redirect("controller_dashboard")

            else:
                messages.error(request, "Role not assigned!")
                return redirect("login")

    else:
        form = UserRegistration()

    return render(request, "registration.html", {"form": form})


# 🔐 Login View
def login_view(request):
    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            role = user.role.upper()   # 🔥 IMPORTANT FIX

            # ROLE BASED REDIRECT AFTER LOGIN
            if role == "VENDOR":
                return redirect("vendor_dashboard")

            elif role == "ORGANIZATION":
                return redirect("organization_dashboard")

            elif role == "CONTROLLER":
                return redirect("controller_dashboard")

            else:
                messages.error(request, "Role not assigned!")
                return redirect("login")

        else:
            messages.error(request, "Invalid Username or Password")

    return render(request, "login.html")


# 🚪 Logout View
def logout_view(request):
    logout(request)
    return redirect("login")