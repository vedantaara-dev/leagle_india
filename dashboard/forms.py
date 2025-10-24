# legal_requests/forms.py
from django import forms
from .models import *
from django.contrib.auth.forms import UserCreationForm # For simplified signup
from django.contrib.auth import get_user_model

from django.contrib.auth.models import User

class LegalRequestForm(forms.ModelForm):
    # Add a field for password if user creation is handled here for guests
    # password = forms.CharField(widget=forms.PasswordInput, required=False, help_text="Set a password for your new account (optional).")

    class Meta:
        model = LegalRequest
        fields = [
            'legal_area', 'description', 'location',
            'contact_name', 'contact_email', 'contact_phone',
            'urgency', 'budget_preference'
        ]
        # Widgets for better HTML rendering (optional but good practice)
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'legal_area': forms.Select(attrs={'class': 'form-select'}), # Add a class for styling
            'urgency': forms.Select(attrs={'class': 'form-select'}),
            'budget_preference': forms.Select(attrs={'class': 'form-select'}),
        }
    
    # Dynamically populate legal areas (optional, can be done in view too)
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['legal_area'].queryset = LegalArea.objects.all().order_by('name')


# users/forms.py (or where you handle user authentication)
# If using a custom User model, this form might need adjustments
class CustomUserCreationForm(UserCreationForm):
    full_name = forms.CharField(max_length=150, required=True, help_text='Required.')
    email = forms.EmailField(max_length=254, required=True, help_text='Required. Enter a valid email address.')
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    )
    phone_number = forms.CharField(validators=[phone_regex], max_length=17, required=True,
                                   help_text="Required. Used for account creation and contact.")


    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('full_name', 'email', 'phone_number', 'username') # Add your custom fields
        # If your User model uses email as username, adjust 'username' field to be 'email'
        # For our case, we'll assume a standard User model but map phone_number to username later.
    
    def clean_username(self):
        # We don't want to use the default username field directly for signup,
        # it will be generated from phone number if not provided
        return None 
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        # If your User model has a `full_name` field
        # user.full_name = self.cleaned_data['full_name'] 
        user.phone_number = self.cleaned_data['phone_number']

        # Set username to phone number if it's a new signup via that path
        if not user.username:
            user.username = self.cleaned_data['phone_number'] # Make phone number the username
        
        if commit:
            user.save()
        return user