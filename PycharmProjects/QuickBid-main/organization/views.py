from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from organization.forms import OrganisationForm
from organization.models import Organisation
from tendor.models import Tender, Bid
from user.decorators import role_required


# Create your views here.
@login_required
@role_required(role='organization')
def organization_dashboard(request):
    organisation = Organisation.objects.get(user=request.user)

    if not organisation:
        return render(request, "dashboard.html", {
            "message": "Organisation not found"
        })
    tenders = Tender.objects.filter(organisation=organisation)

    context = {
        "tenders" : tenders,
        "total_tenders": tenders.count(),
        "open_tenders": tenders.filter(status="OPEN").count(),
        "closed_tenders": tenders.filter(status="CLOSED").count(),
        "awarded_tenders": tenders.filter(status="AWARDED").count(),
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
def bidding_results(request, tender_id):
    tender = get_object_or_404(Tender, id=tender_id)
    bids = Bid.objects.filter(tender=tender).order_by('amount')  # lowest first

    winning_bid = bids.first()  # lowest bid = winner

    return render(request, 'organization/bidding_results.html', {
        'tender': tender,
        'bids': bids,
        'winning_bid': winning_bid
    })
