import time

from django import forms
from django.core.signing import BadSignature, TimestampSigner

from .models import Application, Lead, Service

signer = TimestampSigner(salt="nz-forms")
GENERIC_ERROR = "We couldn't send that. Please try again."


class ProtectedModelForm(forms.ModelForm):
    """Honeypot + signed timestamp. Bots fill the hidden field or submit instantly."""
    website = forms.CharField(required=False, label="", widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))
    ts = forms.CharField(required=False, widget=forms.HiddenInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["ts"].initial = signer.sign(str(int(time.time())))
        for name, field in self.fields.items():
            if name not in ("website", "ts"):
                field.widget.attrs.setdefault("class", "inp")

    def clean(self):
        data = super().clean()
        if data.get("website"):
            raise forms.ValidationError(GENERIC_ERROR)
        try:
            started = int(signer.unsign(data.get("ts") or "", max_age=60 * 60 * 6))
        except (BadSignature, ValueError):
            raise forms.ValidationError(GENERIC_ERROR)
        if time.time() - started < 3:
            raise forms.ValidationError(GENERIC_ERROR)
        return data


class ContactForm(ProtectedModelForm):
    service = forms.ModelChoiceField(queryset=Service.objects.none(), required=False, empty_label="Not sure yet")

    class Meta:
        model = Lead
        fields = ["name", "email", "phone", "country", "topic", "service", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 6})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["service"].queryset = Service.objects.filter(is_published=True)


class ApplicationForm(ProtectedModelForm):
    class Meta:
        model = Application
        fields = ["name", "email", "phone", "country", "skills", "experience", "portfolio_url", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 5})}
        labels = {"skills": "Key skills", "experience": "Years of experience", "portfolio_url": "Portfolio / GitHub / LinkedIn link",
                  "message": "Anything else we should know?"}
