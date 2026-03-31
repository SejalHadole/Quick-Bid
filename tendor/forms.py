from django import forms
from django.utils.timezone import now, make_aware
from .models import Tender, CATEGORY_CHOICES


STATE_CHOICES = [
    ("MH", "Maharashtra"),
    ("DL", "Delhi"),
    ("KA", "Karnataka"),
    ("UP", "Uttar Pradesh"),
    ("GJ", "Gujarat"),
    ("RJ", "Rajasthan"),
    ("TN", "Tamil Nadu"),
    ("WB", "West Bengal"),
    ("MP", "Madhya Pradesh"),
    ("HR", "Haryana"),
]
class TenderForm(forms.ModelForm):

    # ✅ Dropdown for category
    category = forms.ChoiceField(
        choices=CATEGORY_CHOICES,
        required=True
    )

    # ✅ Extra field for "Other"
    other_category = forms.CharField(
        required=False
    )

    # ✅ NEW: PDF Upload Field
    requirement_document = forms.FileField(
        required=False
    )

    state = forms.ChoiceField(choices=STATE_CHOICES, required=True)

    country = forms.CharField(
        initial="India",
        required=True,
        widget=forms.TextInput(attrs={"readonly": "readonly"})
    )
    class Meta:
        model = Tender
        fields = [
            "title",
            "description",
            "category",
            "requirement_document",   # ✅ ADD THIS
            "quantity",
            "street",
            "town",
            "city",
            "state",
            "country",
            "pincode",
            "expected_delivery",
            "tender_open_date",
            "submission_deadline",
        ]

        widgets = {
            "tender_open_date": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "submission_deadline": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "expected_delivery": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

    # ✅ Convert to timezone-aware if needed
    def make_aware_if_needed(self, dt):
        if dt and dt.tzinfo is None:
            return make_aware(dt)
        return dt

    # ✅ PDF Validation
    def clean_requirement_document(self):
        file = self.cleaned_data.get('requirement_document')

        if file:
            if not file.name.endswith('.pdf'):
                raise forms.ValidationError("Only PDF files are allowed.")

        return file

    # ✅ Field-level validation
    def clean_submission_deadline(self):
        deadline = self.cleaned_data.get('submission_deadline')
        deadline = self.make_aware_if_needed(deadline)

        if deadline and deadline < now():
            raise forms.ValidationError("Submission deadline must be in the future.")

        return deadline

    # ✅ Full form validation
    def clean(self):
        cleaned_data = super().clean()

        submission = self.make_aware_if_needed(cleaned_data.get("submission_deadline"))
        opening = self.make_aware_if_needed(cleaned_data.get("tender_open_date"))
        delivery = self.make_aware_if_needed(cleaned_data.get("expected_delivery"))
        category = cleaned_data.get("category")
        other_category = cleaned_data.get("other_category")

        # ✅ Handle "Other" category
        if category == "OTHER":
            if not other_category:
                raise forms.ValidationError("Please specify the other category.")
            cleaned_data["category"] = other_category

        # ✅ Opening date should be before submission deadline
        if opening and submission:
            if opening > submission:
                raise forms.ValidationError(
                    "Tender open date must be before submission deadline."
                )

        # ✅ Delivery date should be after submission deadline
        if delivery and submission:
            if delivery <= submission:
                raise forms.ValidationError(
                    "Expected delivery must be after submission deadline."
                )

        # ✅ Optional: Opening date should not be in past
        if opening and opening < now():
            raise forms.ValidationError(
                "Tender open date cannot be in the past."
            )

        return cleaned_data

        def clean_pincode(self):
            pincode = self.cleaned_data.get("pincode")

            if not pincode.isdigit() or len(pincode) != 6:
                raise forms.ValidationError("Enter a valid 6-digit pincode.")

            return pincode