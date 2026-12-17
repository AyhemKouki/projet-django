from django import forms
from django.core.validators import MaxLengthValidator
from .models import PollutionCategory, PollutionReport


class PollutionCategoryForm(forms.ModelForm):
    """Form for creating/editing pollution categories (admin only)."""

    class Meta:
        model = PollutionCategory
        fields = ["name", "slug", "description", "icon"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g. Illegal dumping"}),
            "slug": forms.TextInput(attrs={"placeholder": "illegal-dumping"}),
            "description": forms.Textarea(attrs={"rows": 3, "placeholder": "Optional description"}),
            "icon": forms.TextInput(attrs={"placeholder": "bi-bottle"}),
        }
        labels = {
            "name": "Category name",
            "slug": "URL slug",
            "description": "Brief description",
            "icon": "Bootstrap icon (e.g. bi-bottle)",
        }


class PollutionReportForm(forms.ModelForm):
    """Form for citizens to submit a new pollution report."""

    class Meta:
        model = PollutionReport
        fields = [
            "title",
            "description",
            "category",
            "latitude",
            "longitude",
            "address",
            "photograph",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Short title for the report"}),
            "description": forms.Textarea(attrs={"rows": 4, "placeholder": "Describe what you see..."}),
            "latitude": forms.NumberInput(attrs={"step": "0.000001", "placeholder": "36.8065"}),
            "longitude": forms.NumberInput(attrs={"step": "0.000001", "placeholder": "10.1815"}),
            "address": forms.TextInput(attrs={"placeholder": "Street name or landmark"}),
            "photograph": forms.FileInput(attrs={"accept": "image/*"}),
        }
        labels = {
            "title": "Report title",
            "description": "Description",
            "category": "Pollution type",
            "latitude": "Latitude",
            "longitude": "Longitude",
            "address": "Location name / address",
            "photograph": "Photo of the incident",
        }

    def clean_photograph(self):
        """Validate uploaded photo size (max 5 MB)."""
        photo = self.cleaned_data.get("photograph")
        if photo:
            # 5 MB in bytes
            max_size = 5 * 1024 * 1024
            if photo.size > max_size:
                raise forms.ValidationError("Photo size must be under 5 MB.")
        return photo