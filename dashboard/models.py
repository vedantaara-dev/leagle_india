from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from master.models import *

# Assuming you have a custom User model at AUTH_USER_MODEL, otherwise use 'auth.User'
from accounts.models import *


class LegalRequest(models.Model):
    URGENCY_CHOICES = [
        ('high', 'High - Urgent'),
        ('medium', 'Medium - Within a week'),
        ('low', 'Low - Just exploring options'),
    ]
    BUDGET_CHOICES = [
        ('hourly', 'Hourly Rate'),
        ('fixed', 'Fixed Fee'),
        ('contingency', 'Contingency'),
        ('flexible', 'Flexible'),
        ('unknown', 'Not Sure Yet'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,related_name="legal_requests",
                             help_text="Associated user account, can be null if guest user.")
    legal_area = models.ForeignKey(LegalArea, on_delete=models.CASCADE,blank=True,null=True,related_name="leaga_areas")
    description = models.TextField(
        help_text="Briefly describe your legal issue.",null=True,blank=True
    )
    location = models.CharField(max_length=200, help_text="City, State/Province",blank=True,null=True)
    
    # Store contact info even if user is not logged in, or for pre-fill
    contact_name = models.CharField(max_length=150,blank=True,null=True)
    contact_email = models.CharField(max_length=100,blank=True,null=True)
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    )
    contact_phone = models.CharField(validators=[phone_regex], max_length=100, unique=True,
                                     help_text="Phone number will be used as username if a new account is created.")

    urgency = models.CharField(max_length=100, choices=URGENCY_CHOICES, default='medium',blank=True,null=True)
    budget_preference = models.CharField(max_length=100, choices=BUDGET_CHOICES, default='unknown',blank=True,null=True)
    
    status = models.CharField(max_length=200, default='pending_match',blank=True,null=True,
                              choices=[
                                  ('pending_match', 'Pending Match'),
                                  ('matched', 'Matched with Lawyer'),
                                  ('in_progress', 'Consultation in Progress'),
                                  ('closed', 'Closed'),
                              ])

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Request by {self.contact_name} for {self.legal_area.name}"

# You would also need a Lawyer model and a LawyerMatch model here,
# but those are beyond the scope of just the frontend modals and user creation.
# This ensures data is stored for the request itself.