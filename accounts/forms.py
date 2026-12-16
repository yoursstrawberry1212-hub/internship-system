
from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import CustomUser
from internships.models import InternshipRequest


# Challenge B: Custom User Creation Form
class CustomUserCreationForm(UserCreationForm):

    email = forms.EmailField(required=True)

    student_id = forms.CharField(
        max_length=10,
        required=False
    )

    faculty = forms.CharField(
        max_length=100,
        required=False
    )

    class Meta:
        model = CustomUser
        fields = [
            'username',
            'email',
            'student_id',
            'faculty',
            'password1',
            'password2',
        ]

    def save(self, commit=True):
        user = super().save(commit=False)

        user.email = self.cleaned_data['email']
        user.student_id = self.cleaned_data['student_id']
        user.faculty = self.cleaned_data['faculty']

        if commit:
            user.save()

        return user


# Challenge D: Internship Request Form
class InternshipRequestForm(forms.ModelForm):

    class Meta:
        model = InternshipRequest

        fields = [
            'company_name',
            'position',
            'start_date',
            'end_date',
        ]

        widgets = {
            'company_name': forms.TextInput(
                attrs={'placeholder': 'Enter company name'}
            ),
            'position': forms.TextInput(
                attrs={'placeholder': 'Enter internship position'}
            ),
            'start_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'end_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }
