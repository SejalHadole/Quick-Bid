from django.shortcuts import redirect
from .models import Vendor

def vendor_profile_required(view_func):
    def wrapper(request, *args, **kwargs):
        vendor, created = Vendor.objects.get_or_create(user=request.user)

        if not vendor.profile_completed:
            return redirect("edit_vendor_profile")

        return view_func(request, *args, **kwargs)

    return wrapper