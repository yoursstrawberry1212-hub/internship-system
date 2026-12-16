
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied

from .forms import CustomUserCreationForm, InternshipRequestForm
from internships.models import InternshipRequest


# Step 4.1: User Login
def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            messages.success(
                request,
                f"Welcome back, {user.username}!"
            )

            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})


# Step 4.2: User Logout
def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


# Challenge C: Dynamic Dashboard
@login_required
def dashboard(request):
    user = request.user
    groups = list(user.groups.values_list('name', flat=True))

    if user.is_superuser or 'Admin' in groups:
        role = 'Admin'
    elif 'Lecturer' in groups:
        role = 'Lecturer'
    elif 'Student' in groups:
        role = 'Student'
    else:
        role = 'No Role Assigned'

    context = {
        'user': user,
        'role': role,
    }

    return render(request, 'accounts/dashboard.html', context)


# Challenge A: Profile Page
@login_required
def profile_view(request):
    user = request.user
    groups = list(user.groups.values_list('name', flat=True))

    if user.is_superuser or 'Admin' in groups:
        role = 'Admin'
    elif 'Lecturer' in groups:
        role = 'Lecturer'
    elif 'Student' in groups:
        role = 'Student'
    else:
        role = 'No Role Assigned'

    context = {
        'user': user,
        'role': role,
    }

    return render(request, 'accounts/profile.html', context)


# Challenge B: Registration Page
def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Registration successful. You can now log in.'
            )

            return redirect('login')
    else:
        form = CustomUserCreationForm()

    return render(request, 'accounts/register.html', {'form': form})


# Challenge D: Student Internship Request
@login_required
def create_internship_request(request):
    if not request.user.groups.filter(name='Student').exists():
        raise PermissionDenied

    if request.method == 'POST':
        form = InternshipRequestForm(request.POST)

        if form.is_valid():
            internship_request = form.save(commit=False)
            internship_request.student = request.user
            internship_request.save()

            messages.success(
                request,
                'Internship request submitted successfully!'
            )

            return redirect('dashboard')
    else:
        form = InternshipRequestForm()

    return render(
        request,
        'accounts/internship_request.html',
        {'form': form}
    )


# Challenge D: Lecturer Review and Approval
@login_required
def lecturer_dashboard(request):
    if not (
        request.user.groups.filter(name='Lecturer').exists()
        or request.user.is_superuser
    ):
        raise PermissionDenied

    if request.method == 'POST':
        request_id = request.POST.get('request_id')
        action = request.POST.get('action')

        internship_request = get_object_or_404(
            InternshipRequest,
            id=request_id
        )

        normalized_action = (action or '').upper()

        if normalized_action in ['APPROVED', 'REJECTED']:
            internship_request.status = normalized_action
            internship_request.save()

            messages.success(
                request,
                f'Request successfully {normalized_action.lower()}!'
            )
        else:
            messages.error(request, 'Invalid action.')

        return redirect('lecturer_dashboard')

    internship_requests = InternshipRequest.objects.select_related(
        'student'
    ).order_by('-id')

    context = {
        'internship_requests': internship_requests,
    }

    return render(
        request,
        'accounts/lecturer_dashboard.html',
        context
    )


# Challenge D: Student My Requests
@login_required
def my_requests(request):
    if not request.user.groups.filter(name='Student').exists():
        raise PermissionDenied

    internship_requests = InternshipRequest.objects.filter(
        student=request.user
    ).order_by('-id')

    context = {
        'internship_requests': internship_requests
    }

    return render(
        request,
        'accounts/my_requests.html',
        context
    )
