from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from user.decorators import role_required
from .models import Complaint, BlockedEntity


# 🔹 CONTROLLER DASHBOARD
@login_required
@role_required(role="controller")
def controller_dashboard(request):

    controller = request.user.controller

    # 🔥 latest complaints first
    complaints = Complaint.objects.select_related(
        'organisation',
        'vendor__user',
        'user'
    ).order_by('-id')

    unique_entities = []
    seen = set()

    for c in complaints:

        org = None

        # 🔥 CASE 1: Organisation is complaining
        if hasattr(c.user, 'organisation'):
            org = c.user.organisation

        # 🔥 CASE 2: Vendor is complaining
        elif c.organisation:
            org = c.organisation

        if not org:
            continue

        # 🔥 FILTER based on controller type
        if org.organisation_type.lower() != controller.controller_type.lower():
            continue

        # 🔥 UNIQUE ENTITY (against whom complaint is made)
        if c.vendor:
            key = f"vendor_{c.vendor.id}"
        elif c.organisation:
            key = f"org_{c.organisation.id}"
        else:
            continue

        # 🔥 IMPORTANT: skip old complaints, keep latest only
        if key in seen:
            continue

        seen.add(key)

        # 🔥 COUNT total complaints
        if c.vendor:
            total = Complaint.objects.filter(vendor=c.vendor).count()
        else:
            total = Complaint.objects.filter(organisation=c.organisation).count()

        c.total_complaints = total

        # 🔥 AUTO BLOCK
        if total >= 3:
            BlockedEntity.objects.update_or_create(
                vendor=c.vendor if c.vendor else None,
                organisation=c.organisation if not c.vendor else None,
                defaults={'blocked': True}
            )

        unique_entities.append(c)

    return render(request, 'controller_dashboard.html', {
        'complaints': unique_entities
    })


# 🔹 COMPLAINT DETAIL (ALL complaints show karega)
@login_required
@role_required(role="controller")
def complaint_detail(request, id):

    complaint = get_object_or_404(Complaint, id=id)

    # 🔥 fetch all complaints of same entity
    if complaint.vendor:
        all_complaints = Complaint.objects.filter(
            vendor=complaint.vendor
        ).select_related('user').order_by('-id')
    else:
        all_complaints = Complaint.objects.filter(
            organisation=complaint.organisation
        ).select_related('user').order_by('-id')

    total_count = all_complaints.count()

    # 🔥 AUTO BLOCK (safety)
    if total_count >= 3:
        BlockedEntity.objects.update_or_create(
            vendor=complaint.vendor if complaint.vendor else None,
            organisation=complaint.organisation if complaint.organisation else None,
            defaults={'blocked': True}
        )

    return render(request, 'complaint_detail.html', {
        'complaint': complaint,
        'total_count': total_count,
        'all_complaints': all_complaints
    })