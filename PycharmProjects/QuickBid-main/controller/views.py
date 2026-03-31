from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Count
from .models import Complaint, BlockedEntity
from django.contrib import messages
from organization.models import Organisation


# 🔹 CONTROLLER DASHBOARD
def controller_dashboard(request):
    controller = request.user.controller

    complaints = Complaint.objects.all()

    unique_entities = []
    seen = set()

    for c in complaints:

        # 🔥 GET RELATED ORGANISATION (IMPORTANT FIX)
        org = None

        if c.organisation:
            org = c.organisation
        elif c.vendor:
            # vendor ke through organisation nikalenge
            if hasattr(c.vendor.user, 'organisation'):
                org = c.vendor.user.organisation

        # ❌ agar org hi nahi mila → skip
        if not org:
            continue

        # 🔥 TYPE FILTER
        if org.organisation_type.lower() != controller.controller_type.lower():
            continue

        # 🔥 UNIQUE ENTITY
        if c.vendor:
            key = f"vendor_{c.vendor.id}"
        else:
            key = f"org_{c.organisation.id}"

        if key in seen:
            continue

        seen.add(key)

        # 🔥 COUNT LOGIC
        if c.vendor:
            total = Complaint.objects.filter(vendor=c.vendor).count()
        else:
            total = Complaint.objects.filter(organisation=c.organisation).count()

        c.total_complaints = total

        # 🔥 AUTO BLOCK
        if total >= 3:
            BlockedEntity.objects.update_or_create(
                vendor=c.vendor if c.vendor else None,
                organisation=c.organisation if c.organisation else None,
                defaults={'blocked': True}
            )

        unique_entities.append(c)

    return render(request, 'controller_dashboard.html', {
        'complaints': unique_entities
    })


# 🔹 DETAIL VIEW (ALL complaints show karega)
def complaint_detail(request, id):
    complaint = get_object_or_404(Complaint, id=id)

    if complaint.vendor:
        total_count = Complaint.objects.filter(vendor=complaint.vendor).count()
    else:
        total_count = Complaint.objects.filter(organisation=complaint.organisation).count()

    # 🔥 AUTO BLOCK (backup safety)
    if total_count >= 3:
        BlockedEntity.objects.update_or_create(
            vendor=complaint.vendor if complaint.vendor else None,
            organisation=complaint.organisation if complaint.organisation else None,
            defaults={'blocked': True}
        )

    return render(request, 'complaint_detail.html', {
        'complaint': complaint,
        'total_count': total_count
    })


@login_required
def create_complaint_org(request, id):
    org = Organisation.objects.get(id=id)

    if request.method == "POST":
        reason = request.POST.get("reason")
        proof = request.FILES.get("proof")

        Complaint.objects.create(
            user=request.user,
            organisation=org,
            complaint_type="organisation",
            reason=reason,
            proof=proof
        )

        messages.success(request, "Complaint submitted successfully")
        return redirect("view_tenders")  # back to tenders page

    return render(request, "create_complaint.html", {"org": org})
