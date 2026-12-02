from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect
from .models import Profile

def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        if not (request.user.is_superuser or profile.is_admin):
            messages.error(request, "You do not have permission to access that page.")
            return redirect("dashboard")
        return view_func(request, *args, **kwargs)
    return wrapper
