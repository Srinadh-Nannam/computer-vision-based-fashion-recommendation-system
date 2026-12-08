from django import forms
from interviews.models import Interview


class InterviewForm(forms.ModelForm):
    class Meta:
        model = Interview
        exclude = ("application", "created_at")
        widgets = {
            "scheduled_date": forms.DateInput(attrs={"type": "date"}),
            "scheduled_time": forms.TimeInput(attrs={"type": "time"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }
