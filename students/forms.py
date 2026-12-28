from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Campus, EligibleStudent, Program, Student


class RegisterForm(UserCreationForm):
    full_name = forms.CharField(max_length=120, label="Full name")
    program = forms.ChoiceField(choices=Program.choices, widget=forms.RadioSelect)
    department = forms.CharField(max_length=80)
    campus = forms.ModelChoiceField(queryset=Campus.objects.all(), empty_label="Choose your campus")

    class Meta:
        model = Student
        fields = ["full_name", "username", "program", "department", "campus"]
        labels = {"username": "Student ID"}

    def clean_username(self):
        student_id = self.cleaned_data["username"].strip().upper()
        if Student.objects.filter(username__iexact=student_id).exists():
            raise forms.ValidationError(
                "This student ID is already registered. If it wasn't you, tell the election committee."
            )
        return student_id

    def save(self, commit=True):
        student = super().save(commit=False)
        student.is_verified = EligibleStudent.matches(
            student.username, student.full_name, student.campus
        )
        if commit:
            student.save()
        return student


class LoginForm(AuthenticationForm):
    username = forms.CharField(label="Student ID", max_length=30)
