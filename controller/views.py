from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from user.decorators import role_required


# Create your views here.
@role_required(role='controller')
@login_required
def controller_dashboard(request):
    return render(request, "controller_dashboard.html")