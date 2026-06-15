from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    username = forms.CharField(
        max_length=30,
        help_text="Choose a username (letters, numbers, and underscores only)."
    )


    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


class ResumeUploadForm(forms.Form):
    resume_file = forms.FileField(
        label='Select Resume (PDF or DOCX)',
        widget=forms.ClearableFileInput(attrs={'accept': '.pdf,.docx'})
    )