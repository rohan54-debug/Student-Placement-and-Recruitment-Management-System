from django import forms

from accounts.forms import BootstrapMixin
from companies.models import Job

from .models import Application, Interview


class ApplicationUpdateForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Application
        fields = ["status", "comments"]
        widgets = {"comments": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class InterviewForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Interview
        fields = ["date", "time", "location", "mode", "notes"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "time": forms.TimeInput(attrs={"type": "time"}),
            "notes": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()

    def clean_date(self):
        from datetime import date
        value = self.cleaned_data["date"]
        if value < date.today() and not self.instance.pk:
            raise forms.ValidationError("Interview date cannot be in the past.")
        return value


class NotificationForm(BootstrapMixin, forms.Form):
    AUDIENCE = [
        ("all", "All approved students"),
        ("job", "Students eligible for a selected job"),
        ("domain", "Students of a domain"),
    ]
    audience = forms.ChoiceField(choices=AUDIENCE)
    job = forms.ModelChoiceField(queryset=Job.objects.all(), required=False, label="Job (if audience = eligible)")
    domain = forms.CharField(required=False, max_length=100, label="Domain (if audience = domain)")
    message = forms.CharField(max_length=300, widget=forms.Textarea(attrs={"rows": 3}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()
        self.fields["job"].widget.attrs["class"] = "form-select"
        self.fields["audience"].widget.attrs["class"] = "form-select"

    def clean(self):
        data = super().clean()
        if data.get("audience") == "job" and not data.get("job"):
            self.add_error("job", "Select a job.")
        if data.get("audience") == "domain" and not data.get("domain"):
            self.add_error("domain", "Enter a domain.")
        return data
