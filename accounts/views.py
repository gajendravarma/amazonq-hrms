from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

@login_required
def profile_view(request):
    return render(request, 'accounts/profile.html', {'user': request.user})

@login_required
def edit_profile(request):
    if request.method == 'POST':
        # Handle profile update
        messages.success(request, 'Profile updated successfully!')
        return redirect('accounts:profile')
    return render(request, 'accounts/edit_profile.html', {'user': request.user})

@login_required
def change_password(request):
    if request.method == 'POST':
        # Handle password change
        messages.success(request, 'Password changed successfully!')
        return redirect('accounts:profile')
    return render(request, 'accounts/change_password.html')
