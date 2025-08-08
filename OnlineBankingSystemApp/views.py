from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import HttpResponse
from django.db import models
from django.contrib.auth.decorators import login_required, user_passes_test
import re

from .forms import ContactForm, UserRegistrationForm, TransferForm
from .models import UserProfile, Transaction, Contact

# Home Page
def home(request):
    return render(request, "home.html", {})

# Contact Page
def contact_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')
        
        Contact.objects.create(name=name, email=email, message=message)
        messages.success(request, "Your message has been sent!")
        return redirect('home')  # or 'contact', depending on your structure

    return redirect('home')

# User Registration
def register_view(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.username = form.cleaned_data.get('email')
            user.set_password(form.cleaned_data.get('password'))
            user.first_name = form.cleaned_data.get('first_name')
            user.last_name = form.cleaned_data.get('last_name')
            user.save()

            UserProfile.objects.create(
                user=user,
                mobile=form.cleaned_data.get('mobile'),
                address=form.cleaned_data.get('address')
            )

            messages.success(request, 'Registration successful! You can now login.')
            return redirect('user_login')
    else:
        form = UserRegistrationForm()
    return render(request, 'register.html', {'form': form})

# User Login

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, "Login successful!")
            return redirect('dashboard')  # or home page
        else:
            messages.error(request, "Invalid username or password.")
    return render(request, 'user_login.html')


# Logout
def logout_view(request):
    logout(request)
    return redirect('home')

# Dashboard
@login_required
def dashboard_view(request):
    return render(request, 'dashboard.html', {})

# View and Update Profile
@login_required
def profile_view(request):
    profile = UserProfile.objects.get(user=request.user)
    if request.method == 'POST':
        profile.mobile = request.POST.get('mobile')
        profile.address = request.POST.get('address')
        if request.FILES.get('profile_photo'):
            profile.profile_photo = request.FILES.get('profile_photo')
        profile.save()
        messages.success(request, 'Profile updated successfully.')
    return render(request, 'profile.html', {'profile': profile})

# Generate ID
@login_required
def generate_id_view(request):
    profile = UserProfile.objects.get(user=request.user)
    return render(request, 'generate_id.html', {'default_id': profile.default_id})

# Set or Reset PIN
@login_required
def set_pin_view(request):
    profile = UserProfile.objects.get(user=request.user)
    if request.method == 'POST':
        new_pin = request.POST.get('pin')
        confirm_pin = request.POST.get('confirm_pin')
        if new_pin != confirm_pin:
            messages.error(request, "PINs do not match.")
        elif not re.match(r'^\d{4}$', new_pin):
            messages.error(request, "PIN must be exactly 4 digits.")
        else:
            profile.pin = new_pin
            profile.save()
            messages.success(request, "PIN set/reset successfully.")
            return redirect('dashboard')
    return render(request, 'set_pin.html', {'profile': profile})

# Transfer Money
@login_required
def transfer_view(request):
    form = TransferForm()
    if request.method == 'POST':
        form = TransferForm(request.POST)
        if form.is_valid():
            recipient_id = form.cleaned_data['recipient_identifier']
            amount = form.cleaned_data['amount']
            pin = form.cleaned_data['pin']
            note = form.cleaned_data['note']

            sender_profile = UserProfile.objects.get(user=request.user)

            if sender_profile.pin != pin:
                messages.error(request, "Invalid PIN.")
                return redirect('transfer')

            if sender_profile.balance < amount:
                messages.error(request, "Insufficient balance.")
                return redirect('transfer')

            try:
                recipient_profile = (
                    UserProfile.objects.filter(default_id=recipient_id).first() or
                    UserProfile.objects.filter(user__email=recipient_id).first() or
                    UserProfile.objects.filter(mobile=recipient_id).first()
                )

                if not recipient_profile:
                    messages.error(request, "Recipient not found.")
                    return redirect('transfer')

                sender_profile.balance -= amount
                recipient_profile.balance += amount
                sender_profile.save()
                recipient_profile.save()

                Transaction.objects.create(
                    sender=request.user,
                    receiver=recipient_profile.user,
                    amount=amount,
                    note=note
                )

                messages.success(request, f'Transferred ₹{amount} successfully to {recipient_profile.user.username}.')
                return redirect('dashboard')

            except Exception as e:
                messages.error(request, f"Transfer failed: {e}")

    return render(request, 'transfer.html', {'form': form})

# Transaction History
@login_required
def transaction_history(request):
    user = request.user
    sent_transactions = Transaction.objects.filter(sender=user).order_by('-timestamp')
    received_transactions = Transaction.objects.filter(receiver=user).order_by('-timestamp')
    return render(request, 'transaction_history.html', {
        'sent_transactions': sent_transactions,
        'received_transactions': received_transactions,
    })

# Account Balance
@login_required
def account_balance(request):
    profile = UserProfile.objects.get(user=request.user)
    return render(request, 'account_balance.html', {'balance': profile.balance})

# Login Options Page
def login_options(request):
    return render(request, 'login_options.html')

# Admin Login
def admin_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, username=email, password=password)
        if user:
            if user.is_superuser or (hasattr(user, 'userprofile') and user.userprofile.is_admin):
                login(request, user)
                return redirect('admin_dashboard')
            else:
                messages.error(request, "You are not authorized to access the admin panel.")
        else:
            messages.error(request, "Invalid email or password.")
    return render(request, 'admin_login.html')

# Admin Check
def is_admin(user):
    return user.is_superuser or (hasattr(user, 'userprofile') and user.userprofile.is_admin)

# Admin Dashboard
@user_passes_test(is_admin)
def admin_dashboard(request):
    contacts = Contact.objects.all().order_by('-submitted_at')
    transactions = Transaction.objects.all().order_by('-timestamp')
    account_count = UserProfile.objects.count()
    total_balance = UserProfile.objects.aggregate(total=models.Sum('balance'))['total']
    return render(request, 'admin_dashboard.html', {
        'contacts': contacts,
        'transactions': transactions,
        'account_count': account_count,
        'total_balance': total_balance,
    })
