from django import forms
from applications.models import JobApplication


class DateInput(forms.DateInput):
    input_type = "date"


class JobApplicationForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        exclude = ("user", "created_at", "updated_at")
        widgets = {
            "applied_date": DateInput(),
            "follow_up_date": DateInput(),
            "description": forms.Textarea(attrs={"rows": 4}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def clean_salary(self):
        salary = self.cleaned_data.get("salary")
        if salary is not None and salary < 0:
            raise forms.ValidationError("Salary cannot be negative.")
        return salary
