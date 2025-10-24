from django.shortcuts import render
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth import login, authenticate, get_user_model
from django.contrib.auth.forms import AuthenticationForm # Django's built-in login form
from django.db import IntegrityError
from django.contrib import messages
from .forms import LegalRequestForm, CustomUserCreationForm # Assuming CustomUserCreationForm is defined here too
from .models import LegalRequest
import json

User = get_user_model()
# Create your views here.

def homepage(request):
    return render(request, 'dashboard/homepage.html')

def dashboard(request):
    return render(request, 'dashboard/dashboard.html')


# --- Authentication Views ---

@require_POST
def user_login(request):
    form = AuthenticationForm(request, data=request.POST)
    if form.is_valid():
        user = form.get_user()
        login(request, user)
        return JsonResponse({'success': True, 'message': 'Logged in successfully!'})
    else:
        # form.errors will contain a dictionary of errors
        return JsonResponse({'success': False, 'message': 'Login failed', 'errors': form.errors}, status=400)

@require_POST
def user_signup(request):
    form = CustomUserCreationForm(request.POST) # Use your custom form
    if form.is_valid():
        try:
            user = form.save()
            # Log the user in immediately after signup
            login(request, user)
            return JsonResponse({'success': True, 'message': 'Account created and logged in successfully!'})
        except IntegrityError:
            return JsonResponse({'success': False, 'message': 'A user with this phone number or email already exists.'}, status=409)
        except Exception as e:
            return JsonResponse({'success': False, 'message': f'An unexpected error occurred: {str(e)}'}, status=500)
    else:
        return JsonResponse({'success': False, 'message': 'Signup failed', 'errors': form.errors}, status=400)


# --- Talk to Lawyer View ---

@require_POST
def submit_legal_request(request):
    form = LegalRequestForm(request.POST)
    if form.is_valid():
        # Check if user is logged in
        current_user = None
        if request.user.is_authenticated:
            current_user = request.user
        
        contact_phone = form.cleaned_data['contact_phone']
        
        # Scenario 1: User is logged in, link request to them
        if current_user:
            legal_request = form.save(commit=False)
            legal_request.user = current_user
            legal_request.save()
            # Optionally update user's phone/email if they are different from what's stored
            if not current_user.phone_number and legal_request.contact_phone:
                current_user.phone_number = legal_request.contact_phone
                current_user.save()

            return JsonResponse({'success': True, 'message': 'Legal request submitted successfully!'})

        # Scenario 2: Guest user, create a new user account if phone number doesn't exist
        else:
            try:
                # Try to find an existing user by phone number
                existing_user = User.objects.get(username=contact_phone)
                # If found, associate the request with this user
                legal_request = form.save(commit=False)
                legal_request.user = existing_user
                legal_request.save()
                return JsonResponse({
                    'success': True,
                    'message': 'Legal request submitted and linked to existing account!'
                })

            except User.DoesNotExist:
                # No user with this phone number exists, create a new user
                try:
                    # Create a temporary password for the new user, they can reset it later
                    # Or, design a flow for them to set it. For simplicity, we'll use a random one.
                    # IMPORTANT: For a real system, you'd want to email them a password reset link
                    # or prompt them to set a password after request submission.
                    
                    new_user = User.objects.create_user(
                        username=contact_phone, # Phone number as username
                        email=form.cleaned_data['contact_email'],
                        password=User.objects.make_random_password(length=12) # Random password
                    )
                    new_user.full_name = form.cleaned_data['contact_name'] # Assuming your User model has full_name
                    new_user.phone_number = contact_phone # Assuming your User model has phone_number
                    new_user.save()

                    # Now save the legal request and link to the new user
                    legal_request = form.save(commit=False)
                    legal_request.user = new_user
                    legal_request.save()

                    # Optionally log the new user in directly after creation
                    login(request, new_user)

                    return JsonResponse({
                        'success': True,
                        'message': 'Legal request submitted, new account created, and logged in!',
                        'user_created': True
                    })

                except IntegrityError:
                    return JsonResponse({'success': False, 'message': 'An account with this email or phone number already exists.'}, status=409)
                except Exception as e:
                    return JsonResponse({'success': False, 'message': f'Error creating user: {str(e)}'}, status=500)
    else:
        # Form validation failed
        return JsonResponse({'success': False, 'message': 'Invalid input for legal request', 'errors': form.errors}, status=400)