from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.template import loader
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.db.models import Count
from user.decorators import role_required
from .forms import TenderForm
from .models import Tender, Bid, TenderAward
from vendor.models import Vendor
from organization.models import Organisation
from django.contrib import messages
from .services import process_expired_tenders
from datetime import datetime, timedelta


# Create your views here.
@login_required
@role_required(role='organization')
def create_tender(request):
    organisation = Organisation.objects.get(user=request.user)

    if not organisation.profile_completed:
        messages.warning(request, "Please complete your organisation profile first.")
        return redirect("edit_organisation_profile")

    if request.method == "POST":
        form = TenderForm(request.POST, request.FILES)

        if form.is_valid():
            tender = form.save(commit=False)

            print("FILES:", request.FILES)
            print("ERRORS:", form.errors)

            # ✅ Assign organisation & default status
            tender.organisation = organisation
            tender.status = "OPEN"

            # ✅ Handle "Other" category
            category = form.cleaned_data.get("category")
            other_category = form.cleaned_data.get("other_category")

            if category == "OTHER":
                tender.category = "OTHER"  # 👈 FIX
                tender.other_category = other_category
            else:
                tender.category = category
                tender.other_category = None

            opening_date = request.POST.get("tender_open_date")

            if opening_date:
                opening_date = datetime.fromisoformat(opening_date)
                opening_date = timezone.make_aware(opening_date)

                if opening_date <= timezone.now():
                    opening_date = timezone.now() + timedelta(minutes=1)

                tender.tender_open_date = opening_date
            else:
                tender.tender_open_date = timezone.now() + timedelta(minutes=1)

            tender.save()

            messages.success(request, "Tender created successfully!")
            return redirect("organization_dashboard")
        else:
            print(form.errors)

    else:
        form = TenderForm()

    return render(request, "create_tender.html", {"form": form})

@login_required
@role_required(role='organization')
def edit_tender(request, tender_id):

    tender = get_object_or_404(Tender, id=tender_id)

    if request.method == "POST":

        tender.title = request.POST.get("title")
        tender.description = request.POST.get("description")
        tender.estimated_budget = request.POST.get("estimated_budget")
        tender.quantity = request.POST.get("quantity")
        tender.delivery_location = request.POST.get("delivery_location")

        tender.save()

        return redirect("organisation_tenders")

    return render(request, "tender/edit_tender.html", {"tender": tender})


@login_required
@role_required(role='organization')
def tender_list(request):

    # 🔥 Auto process expired tenders
    process_expired_tenders()

    user = request.user
    category = request.GET.get('category')

    # 🔥 ORGANIZATION VIEW
    if user.role == "organization":
        organisation = Organisation.objects.get(user=user)

        if category:
            tenders = Tender.objects.filter(
                organisation=organisation,
                category__icontains=category
            ).order_by('-created_at')
        else:
            tenders = Tender.objects.filter(
                organisation=organisation
            ).order_by('-created_at')

    # 🔥 VENDOR VIEW
    else:
        if category:
            tenders = Tender.objects.filter(
                status="OPEN",
                category__icontains=category
            ).order_by('-created_at')
        else:
            tenders = Tender.objects.filter(
                status="OPEN"
            ).order_by('-created_at')

    # ✅ Get categories for filter UI
    categories = Tender.objects.values_list('category', flat=True).distinct()

    # Attach bid count
    for tender in tenders:
        tender.bid_count = Bid.objects.filter(tender=tender).count()

    return render(request, "tenders_list.html", {
        "tenders": tenders,
        "categories": categories
    })


def tender_detail(request, tender_id):
    tender = Tender.objects.get(id=tender_id)

    return render(request, "tender_detail.html", {
        "tender": tender
    })


@login_required
@role_required(role='organization')
def extend_deadline(request, tender_id):
    organisation = Organisation.objects.get(user=request.user)
    tender = Tender.objects.get(id=tender_id, organisation=organisation)

    if Bid.objects.filter(tender=tender).exists():
        return HttpResponse("Cannot extend deadline")

    if request.method == "POST":
        new_deadline = request.POST.get("deadline")

        print("Received:", new_deadline)

        if new_deadline:
            try:
                parsed_date = datetime.fromisoformat(new_deadline)
                print("Parsed:", parsed_date)

                tender.submission_deadline = parsed_date
                tender.status= "OPEN"
                tender.save()

                print("Saved:", tender.submission_deadline)

            except Exception as e:
                return HttpResponse(f"Error: {e}")

    return redirect('tenders_list')