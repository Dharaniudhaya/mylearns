from django import forms
from django.contrib.auth.models import User

from .models import UserProfile


class SignUpForm(forms.Form):
    first_name = forms.CharField(max_length=50, widget=forms.TextInput(attrs={"placeholder": "Your first name"}))
    username = forms.CharField(max_length=50, widget=forms.TextInput(attrs={"placeholder": "Choose a username"}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={"placeholder": "you@example.com"}))
    password = forms.CharField(min_length=6, widget=forms.PasswordInput(attrs={"placeholder": "Create a password (min 6 chars)"}))
    native_language = forms.CharField(max_length=50, initial="English", widget=forms.TextInput(attrs={"placeholder": "e.g. English"}))

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("That username is already taken.")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


class ProfileSettingsForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = [
            "bio",
            "native_language",
            "daily_xp_goal",
            "daily_goal_minutes",
            "avatar_style",
            "reminder_enabled",
            "reminder_time",
            "sound_enabled",
            "reduced_motion",
        ]
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 3}),
            "reminder_time": forms.TimeInput(attrs={"type": "time"}),
        }
