from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import User


def login_view(request):
    """Custom Login view for staff and administrators."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            if user.is_active:
                login(request, user)
                messages.success(request, f"Welcome back, {user.get_full_name() or user.username} ({user.get_role_display()}).")
                next_url = request.GET.get('next')
                return redirect(next_url if next_url else 'dashboard')
            else:
                messages.error(request, "This account is inactive. Please contact your administrative officer.")
        else:
            messages.error(request, "Invalid username or password. Please try again.")

    return render(request, 'accounts/login.html')


def logout_view(request):
    """Custom Logout view."""
    if request.method == 'POST' or request.method == 'GET':
        logout(request)
        messages.info(request, "You have been securely signed out.")
        return redirect('login')


@login_required
def profile_view(request):
    """User profile and operational jurisdiction summary."""
    user = request.user
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()
        mobile = request.POST.get('mobile', '').strip()
        designation = request.POST.get('designation', '').strip()

        user.first_name = first_name
        user.last_name = last_name
        user.email = email
        user.mobile = mobile
        user.designation = designation
        user.save()
        messages.success(request, "Your profile information has been successfully updated.")
        return redirect('profile')

    return render(request, 'accounts/profile.html', {'user_obj': user})


@login_required
def dashboard_redirect(request):
    """Directs authenticated users to the central dashboard."""
    return redirect('dashboard')
