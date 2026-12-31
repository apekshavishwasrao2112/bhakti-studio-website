from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods, require_POST


@require_http_methods(["GET", "POST"])
def admin_login(request):
    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST.get("username", "").strip(),
            password=request.POST.get("password", "").strip(),
        )
        if user is not None and user.is_staff:
            login(request, user)
            return redirect("admin_dashboard")
        return render(
            request,
            "admin_login.html",
            {"error": "Invalid username or password"},
        )
    return render(request, "admin_login.html")


@login_required
@staff_member_required
@require_POST
def admin_logout(request):
    logout(request)
    return redirect("admin_login")
