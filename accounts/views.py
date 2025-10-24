from django.shortcuts import render
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db import IntegrityError
from .models import UserProfile
from django.contrib.auth import logout
from django.shortcuts import redirect

# Create your views here.



@csrf_exempt
def ajax_signup(request):
    if request.method == "POST":
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone_number')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            return JsonResponse({'status': 'error', 'message': 'Passwords do not match.'})

        if User.objects.filter(username=email).exists():
            return JsonResponse({'status': 'error', 'message': 'Email already registered.'})

        try:
            user = User.objects.create_user(username=email, email=email, password=password)
            user.save()

            # Update profile fields
            profile = user.profile
            profile.full_name = full_name
            profile.contact_phone = phone
            profile.save()

            login(request, user)
            return JsonResponse({'status': 'success', 'message': 'Signup successful! Welcome to Leagle Access.'})

        except IntegrityError:
            return JsonResponse({'status': 'error', 'message': 'Phone number already in use.'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})

    return JsonResponse({'status': 'error', 'message': 'Invalid request method.'})


@csrf_exempt
def ajax_login(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = authenticate(username=email, password=password)
        if user:
            login(request, user)
            return JsonResponse({'status': 'success', 'message': 'Login successful!'})
        else:
            return JsonResponse({'status': 'error', 'message': 'Invalid email or password.'})

    return JsonResponse({'status': 'error', 'message': 'Invalid request method.'})

@csrf_exempt
def logout_user(request):
    logout(request)
    return JsonResponse({'success': True})