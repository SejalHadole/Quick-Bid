from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from user.decorators import role_required
from tendor.models import Tender, Bid, TenderAward
from vendor.forms import VendorProfileForm
from vendor.models import Vendor
from django.utils import timezone
from django.contrib import messages
from .decorators import vendor_profile_required
from tendor.services import process_expired_tenders


# ✅ DASHBOARD
@login_required
@role_required(role='vendor')
@vendor_profile_required
def vendor_dashboard(request):
    vendor, created = Vendor.objects.get_or_create(user=request.user)
    bids = Bid.objects.filter(vendor=vendor)

    # ✅ FIX: Apply status logic to recent bids
    recent_bids = bids.order_by('-id')[:5]

    for bid in recent_bids:
        award = TenderAward.objects.filter(tender=bid.tender).first()

        if award:
            if award.vendor == vendor:
                bid.bid_status = "WINNER"
            else:
                bid.bid_status = "REJECTED"
        else:
            bid.bid_status = "PENDING"   # better name than SUBMITTED

    return render(request, "vendor_dashboard.html", {
        "vendor": vendor,
        "recent_bids": recent_bids,
        "total_bids": bids.count(),
        "active_bids": bids.filter(bid_status="SUBMITTED").count(),
        "won_bids": bids.filter(bid_status="WINNER").count(),
    })

# ✅ APPLY BID
@login_required
@role_required(role='vendor')
@vendor_profile_required
def apply_bid(request, tender_id):
    tender = get_object_or_404(Tender, id=tender_id)
    vendor, created = Vendor.objects.get_or_create(user=request.user)

    # 🔒 Tender must be open
    if tender.status != 'OPEN':
        messages.error(request, "Bidding is closed for this tender ❌")
        return redirect('view_tenders')

    # ⏳ Deadline check
    if tender.submission_deadline < timezone.now():
        messages.error(request, "Submission deadline has passed ⏳")
        return redirect('view_tenders')

    # 🚫 Prevent duplicate bid  ⭐ THIS IS YOUR MAIN POPUP
    if Bid.objects.filter(tender=tender, vendor=vendor).exists():
        messages.warning(request, "You have already applied for this tender ⚠")
        return redirect('view_tenders')

    # ✅ Submit Bid
    if request.method == "POST":
        bid_price = request.POST.get('bid_price')
        completion_time = request.POST.get('completion_time')
        proposal = request.POST.get('proposal')
        experience = request.POST.get('experience')

        Bid.objects.create(
            tender=tender,
            vendor=vendor,
            bid_price=bid_price,
            completion_time_days=completion_time,
            proposal_description=proposal,
            experience_years=experience
        )

        messages.success(request, "Bid submitted successfully 🎉")
        return redirect('my_bids')

    return render(request, 'apply_bid.html', {'tender': tender})


# ✅ MY BIDS
@login_required
@role_required(role='vendor')
@vendor_profile_required
def my_bids(request):
    process_expired_tenders()

    vendor, created = Vendor.objects.get_or_create(user=request.user)

    bids = Bid.objects.filter(vendor=vendor)

    award = None

    for bid in bids:
        award = TenderAward.objects.filter(tender=bid.tender).first()

        if award:
            if award.vendor == vendor:
                bid.bid_status = "WINNER"
            else:
                bid.bid_status = "REJECTED"
        else:
            bid.bid_status = "SUBMITTED"

    return render(request, 'my_bids.html', {'bids': bids, "award": award})


# ✅ VIEW PROFILE
@login_required
@role_required(role='vendor')
def vendor_profile(request):
    vendor, created = Vendor.objects.get_or_create(user=request.user)

    if not vendor.profile_completed:
        messages.warning(request, "Please complete your profile first")
        return redirect('edit_vendor_profile')

    return render(request, 'vendor_profile.html', {'vendor': vendor})


# ✅ EDIT PROFILE
@login_required
@role_required(role='vendor')
def edit_vendor_profile(request):
    vendor, created = Vendor.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = VendorProfileForm(request.POST, instance=vendor)

        if form.is_valid():
            vendor = form.save(commit=False)
            vendor.profile_completed = True  # ✅ mark complete
            vendor.save()

            messages.success(request, "Profile updated successfully!")
            return redirect("vendor_dashboard")

    else:
        form = VendorProfileForm(instance=vendor)

    return render(request, "edit_vendor_profile.html", {"form": form})


# ✅ VIEW TENDERS
@login_required
@role_required(role='vendor')
@vendor_profile_required
def view_tenders(request):
    process_expired_tenders()

    category = request.GET.get('category')

    if category:
        tenders = Tender.objects.filter(
            category__icontains=category,
            status='OPEN'
        ).order_by('-created_at')
    else:
        tenders = Tender.objects.filter(
            status='OPEN'
        ).order_by('-created_at')

    categories = Tender.objects.values_list('category', flat=True).distinct()

    return render(request, 'view_tenders.html', {
        'tenders': tenders,
        'categories': categories
    })


from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash


@login_required
@role_required(role='vendor')
def change_password(request):
    if request.method == "POST":
        form = PasswordChangeForm(request.user, request.POST)

        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # ✅ keeps user logged in
            messages.success(request, "Password updated successfully!")
            return redirect('vendor_dashboard')
    else:
        form = PasswordChangeForm(request.user)

    return render(request, "change_password.html", {"form": form})


from controller.models import Complaint
from organization.models import Organisation
from tendor.models import Tender


@login_required
@role_required(role='vendor')
@vendor_profile_required
def raise_complaint(request, tender_id):
    tender = get_object_or_404(Tender, id=tender_id)
    organisation = tender.organisation

    # 🔴 STEP 1 — Check existing complaint BEFORE POST
    existing_complaint = Complaint.objects.filter(
        user=request.user,
        organisation=organisation
    ).first()

    if existing_complaint:
        messages.error(request, "You have already submitted a complaint for this organisation.")
        return redirect("my_bids")

    # 🔵 STEP 2 — Save complaint
    if request.method == "POST":
        reason = request.POST.get("reason")
        proof = request.FILES.get("proof")

        Complaint.objects.create(
            user=request.user,
            vendor=None,
            organisation=organisation,
            tender=tender,
            complaint_type="organisation",
            reason=reason,
            proof=proof
        )

        controller_type = tender.organisation.organisation_type

        messages.success(request, f"Complaint submitted successfully! Sent to {controller_type} Controller.")
        return redirect("view_tenders")

    return render(request, "raise_complaint.html", {"tender": tender})


@login_required
@role_required(role='vendor')
@vendor_profile_required
def view_tenders(request):
    category = request.GET.get('category')

    if category:
        tenders = Tender.objects.filter(
            category__icontains=category,
            status='OPEN'
        ).order_by('-created_at')
    else:
        tenders = Tender.objects.filter(
            status='OPEN'
        ).order_by('-created_at')

    categories = Tender.objects.values_list('category', flat=True).distinct()

    return render(request, 'view_tenders.html', {
        'tenders': tenders,
        'categories': categories
    })


from tendor.models import Tender


@login_required
@role_required(role='vendor')
def tender_detail(request, tender_id):
    tender = get_object_or_404(Tender, id=tender_id)
    return render(request, "tender_detail.html", {"tender": tender})
