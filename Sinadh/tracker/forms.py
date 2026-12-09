from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Application, Interview, Profile


class StyledFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.setdefault("class", "form-check-input")
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs.setdefault("class", "form-select")
            else:
                field.widget.attrs.setdefault("class", "form-control")


class RegisterForm(StyledFormMixin, UserCreationForm):
    full_name = forms.CharField(max_length=150, label="Full name")
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ("full_name", "username", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data["full_name"]
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            Profile.objects.get_or_create(user=user)
        return user


class LoginForm(StyledFormMixin, AuthenticationForm):
    remember = forms.BooleanField(required=False, label="Keep me logged in")

    def clean(self):
        username = self.cleaned_data.get("username", "")
        if "@" in username:
            user = User.objects.filter(email__iexact=username).first()
            if user:
                self.cleaned_data["username"] = user.get_username()
        return super().clean()


class ApplicationForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Application
        exclude = ("user", "created_at", "updated_at")
        widgets = {
            "applied_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 4}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }


class InterviewForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Interview
        exclude = ("user", "created_at")
        widgets = {
            "interview_date": forms.DateInput(attrs={"type": "date"}),
            "interview_time": forms.TimeInput(attrs={"type": "time"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["application"].queryset = Application.objects.filter(user=user)


class ProfileForm(StyledFormMixin, forms.ModelForm):
    full_name = forms.CharField(max_length=150, label="Full name")
    email = forms.EmailField()

    class Meta:
        model = Profile
        fields = ("phone", "location")

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        if user:
            self.fields["full_name"].initial = user.first_name
            self.fields["email"].initial = user.email

    def save(self, commit=True):
        profile = super().save(commit=False)
        if self.user:
            names = self.cleaned_data["full_name"].strip().split(" ", 1)
            self.user.first_name = names[0]
            self.user.last_name = names[1] if len(names) > 1 else ""
            self.user.email = self.cleaned_data["email"]
            if commit:
                self.user.save()
                profile.user = self.user
                profile.save()
        return profile
