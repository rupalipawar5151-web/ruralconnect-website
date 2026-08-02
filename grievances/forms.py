import re
from django import forms


GRIEVANCE_CATEGORIES = [
    ('Water Supply', 'Water Supply'),
    ('Electricity', 'Electricity'),
    ('Health & Sanitation', 'Health & Sanitation'),
    ('Roads & Infrastructure', 'Roads & Infrastructure'),
    ('Education', 'Education'),
    ('Land Dispute', 'Land Dispute'),
    ('Corruption', 'Corruption'),
    ('Other', 'Other'),
]

# Regex pattern for a valid 10-digit Indian mobile number,
# starting with 6, 7, 8, or 9 (matches the same rule used in script.js)
MOBILE_NUMBER_PATTERN = re.compile(r'^[6-9]\d{9}$')

# Regex pattern for a village name: letters and spaces only, 2-50 characters
VILLAGE_NAME_PATTERN = re.compile(r'^[A-Za-z][A-Za-z\s]{1,49}$')


class GrievanceForm(forms.Form):
    """
    This form collects a grievance submission from a villager.
    It is a plain Form (not a ModelForm) because our data will be
    stored in MongoDB, not Django's default SQL database.
    """

    full_name = forms.CharField(
        max_length=100,
        required=True,
        label="Full Name"
    )

    village_name = forms.CharField(
        max_length=50,
        required=True,
        label="Village Name"
    )

    mobile_number = forms.CharField(
        max_length=10,
        required=True,
        label="Mobile Number"
    )

    category = forms.ChoiceField(
        choices=GRIEVANCE_CATEGORIES,
        required=True,
        label="Grievance Category"
    )

    description = forms.CharField(
        widget=forms.Textarea,
        required=True,
        label="Describe the Issue"
    )

    def clean_mobile_number(self):
        """
        Django automatically calls this method when validating the
        'mobile_number' field, because the method name matches the
        pattern clean_<fieldname>.
        """
        # self.cleaned_data holds field values that already passed basic validation
        mobile = self.cleaned_data.get('mobile_number', '').strip()

        if not MOBILE_NUMBER_PATTERN.match(mobile):
            # Raising a ValidationError here tells Django: "this value is invalid."
            # Django will attach this message to the field automatically.
            raise forms.ValidationError(
                "Enter a valid 10-digit mobile number starting with 6, 7, 8, or 9."
            )

        # If validation passes, we must return the cleaned value
        return mobile

    def clean_village_name(self):
        """
        Same pattern as above, but for the village name field.
        """
        village = self.cleaned_data.get('village_name', '').strip()

        if not VILLAGE_NAME_PATTERN.match(village):
            raise forms.ValidationError(
                "Village name should only contain letters and spaces (2-50 characters)."
            )

        return village

    def clean_description(self):
        """
        Ensures the description is meaningful, not just a couple of characters.
        """
        description = self.cleaned_data.get('description', '').strip()

        if len(description) < 10:
            raise forms.ValidationError(
                "Please describe the issue in at least 10 characters."
            )

        return description