from django import forms
from .models import LRReceipt,StaffProfile,ShipmentTracking

from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm

class LRReceiptForm(forms.ModelForm):

    class Meta:
        model = LRReceipt

        exclude = [
            "lr_number",
            "verification_code",
            "status",
            "qr_ccode"
        ]
class LRTrackingForm(forms.Form):
    
    lr_number = forms.CharField(max_length=20,label="LR Number")
    mobile = forms.CharField(max_length=10,label="Enter Sender/Receiver Mobile Number") 

class ShipmentTrackingForm(forms.ModelForm):

    class Meta:
        model = ShipmentTracking

        fields = [
            "lr",
            "status",
            "location",
            "transport_mode",
            "vehicle_number",
            "remarks",
        ]

class StaffCreateForm(forms.Form):

    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)
    email = forms.EmailField(required=False)
    first_name = forms.CharField(max_length=150,required=False)
    last_name = forms.CharField(max_length=150,required=False)
    role = forms.ChoiceField(choices=StaffProfile.ROLE_CHOICES)
    
    def clean_username(self):
        username = self.cleaned_data["username"]
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("This username already exists.")
        return username

    def save(self):
        user = User.objects.create_user(
            username=self.cleaned_data["username"],
            password=self.cleaned_data["password"],
            email=self.cleaned_data["email"],
            first_name=self.cleaned_data["first_name"],
            last_name=self.cleaned_data["last_name"],
        )

        StaffProfile.objects.create(
            user=user,
            role=self.cleaned_data["role"]
        )

        return user
class ShipmentAssignmentForm(forms.ModelForm):

    class Meta:
        model = LRReceipt

        fields = [
            "booking_staff",
            "driver",
            "delivery_staff",
        ]

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields["booking_staff"].queryset = (
            StaffProfile.objects.filter(role="BOOKING")
        )
        
        self.fields["driver"].queryset = (
            StaffProfile.objects.filter(role="DRIVER")
        )

        self.fields["delivery_staff"].queryset = (
            StaffProfile.objects.filter(role="DELIVERY")
        )
class DriverAssignmentForm(forms.Form):

    driver = forms.ModelChoiceField(
        queryset=StaffProfile.objects.filter(role="DRIVER"),empty_label="Select Driver")

    vehicle_number = forms.CharField(max_length=50)
    
class ShipmentFilterForm(forms.Form):

    ROLE_STATUS_CHOICES = {
        "BOOKING": [
            ("", "All"),
            ("Booked", "Booked"),
            ("Packed", "Packed"),
        ],

        "DRIVER": [
            ("", "All"),
            ("Packed", "Packed"),
            ("Loaded", "Loaded"),
            ("Hub Arrival", "Reached Hub"),
        ],

        "HUB_MANAGER": [
            ("", "All"),
            ("Hub Arrival", "Reached Hub"),
            ("Received", "Received"),
            ("Out for Delivery", "Out for Delivery"),
        ],

        "DELIVERY": [
            ("", "All"),
            ("Out for Delivery", "Out for Delivery"),
            ("Delivered", "Delivered"),
        ],
    }

    lr_number = forms.CharField(
        required=False,
        label="LR Number"
    )

    status = forms.ChoiceField(
        required=False,
        label="Status",
        choices=[]
    )

    from_date = forms.DateField(
        required=False,
        label="From Date",
        widget=forms.DateInput(
            attrs={"type": "date"}
        )
    )

    to_date = forms.DateField(
        required=False,
        label="To Date",
        widget=forms.DateInput(
            attrs={"type": "date"}
        )
    )

    def __init__(self, *args, **kwargs):

        role = kwargs.pop("role", None)

        super().__init__(*args, **kwargs)

        self.fields["status"].choices = (
            self.ROLE_STATUS_CHOICES.get(
                role,
                [("", "All")]
            )
        )

class CustomerRegistrationForm(forms.ModelForm):

    password = forms.CharField(widget=forms.PasswordInput)

    password_confirm = forms.CharField(widget=forms.PasswordInput)
    class Meta:
        model = User
        fields = [
            "first_name",
            "email",
            "password",
        ]
    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError(
                "An account with this email already exists."
            )
        return email
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")
        if (password and password_confirm and password != password_confirm):
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data

class CustomerLoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)        