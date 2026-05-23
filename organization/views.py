from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from organization.forms import OrganisationForm, ComplaintForm
from organization.models import Organisation
from tendor.models import Tender, Bid, TenderAward
from user.decorators import role_required
from django.contrib import messages
from controller.models import Complaint


# Create your views here.
@login_required
@role_required(role='organization')
def organization_dashboard(request):
    # Logged in organisation user
    org = request.user.organisation

    # All tenders of this organisation
    tenders = Tender.objects.filter(organisation=org)

    total_tenders = tenders.count()
    open_tenders = tenders.filter(status='OPEN').count()
    closed_tenders = tenders.filter(status='CLOSED').count()
    awarded_tenders = tenders.filter(status='AWARDED').count()

    context = {
        'total_tenders': total_tenders,
        'open_tenders': open_tenders,
        'closed_tenders': closed_tenders,
        'awarded_tenders': awarded_tenders,
        'recent_tenders': tenders.order_by('-id')[:5],
    }

    return render(request, "organization_dashboard.html", context)




@login_required
@role_required(role='organization')
def edit_organisation_profile(request):
    organisation = Organisation.objects.get(user=request.user)

    if request.method == "POST":
        form = OrganisationForm(request.POST, instance=organisation)

        if form.is_valid():
            org = form.save(commit=False)

            # 🔥 update completion status
            org.update_completion_status()

            org.save()

            return redirect("organisation_profile")

    else:
        form = OrganisationForm(instance=organisation)

    return render(request, "edit_profile.html", {
        "form": form
    })


@login_required
@role_required(role='organization')
def organisation_profile(request):
    organisation = Organisation.objects.get(user=request.user)

    return render(request, "profile.html", {
        "organisation": organisation
    })


@login_required
@role_required(role='organization')
def bid_result(request, tender_id):
    tender = get_object_or_404(Tender, id=tender_id)

    bids = Bid.objects.filter(tender=tender)

    # 🔥 Get awarded result
    awarded = TenderAward.objects.filter(tender=tender).first()

    winning_bid = awarded.winning_bid if awarded else None

    context = {
        'tender': tender,
        'bids': bids,
        'winning_bid': winning_bid,
        'awarded': awarded
    }

    return render(request, 'bid_result.html', context)


@login_required
@role_required(role='organization')
def create_complaint(request, tender_id):
    tender = get_object_or_404(Tender, id=tender_id)

    # Get winning bid
    awarded = TenderAward.objects.filter(tender=tender).first()
    if not awarded:
        return redirect('dashboard')

    winning_bid = awarded.winning_bid
    if not winning_bid:
        return redirect('dashboard')

    # 🔥🔥 STEP 1 — CHECK DUPLICATE COMPLAINT
    if request.user.role == "organization":
        already_exists = Complaint.objects.filter(
            user=request.user,
            vendor=winning_bid.vendor,
            complaint_type="vendor"
        ).exists()

    elif request.user.role == "vendor":
        already_exists = Complaint.objects.filter(
            user=request.user,
            organisation=tender.organisation,
            complaint_type="organisation"
        ).exists()

    if already_exists:
        messages.error(request, "Complaint already submitted!")
        return redirect('bid_result', tender_id=tender.id)

    # FORM
    form = ComplaintForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            complaint = form.save(commit=False)
            complaint.user = request.user
            complaint.tender = tender

            # 🔥 Who is complaining?
            if request.user.role == 'organization':
                complaint.vendor = winning_bid.vendor
                complaint.complaint_type = 'vendor'

            elif request.user.role == 'vendor':
                complaint.organisation = tender.organisation
                complaint.complaint_type = 'organisation'

            complaint.save()

            # 🔥 CONTROLLER TYPE (IMPORTANT LINE)
            controller_type = tender.organisation.organisation_type

            messages.success(
                request,
                f"Complaint submitted successfully! Sent to {controller_type} Controller."
            )

            return redirect('bid_result', tender_id=tender.id)

    return render(request, 'submit_complaint.html', {
        'form': form,
        'tender': tender,
        'winning_bid': winning_bid
    })


@login_required
@role_required(role='organization')
def organisation_complaints(request):
    organisation = request.user.organisation

    complaints = Complaint.objects.filter(
        organisation=organisation,
        complaint_type="organisation"
    ).order_by("-id")

    return render(request, "organisation_complaints.html", {
        "complaints": complaints
    })
