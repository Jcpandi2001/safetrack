from django import forms
from .models import Quotation,QuotationResponse

class QuotationForm(forms.ModelForm):
    
    class Meta:
        model=Quotation
        fields="__all__"
class QuotationResponseForm(forms.ModelForm):

    class Meta:
        model = QuotationResponse
        fields = [
            "freight_charge",
            "packaging_charge",
            "loading_charge",
            "unloading_charge",
            "insurance_charge",
            "other_charge",
            "discount",
            "tax_percentage",
            "remarks",
            "valid_until",
        ]
        widgets = {
            "freight_charge": forms.NumberInput(
                attrs={
                    "step": "0.01",
                    "min": "0"
                }
            ),
            "packaging_charge": forms.NumberInput(
                attrs={
                    "step": "0.01",
                    "min": "0"
                }
            ),
            "loading_charge": forms.NumberInput(
                attrs={
                    "step": "0.01",
                    "min": "0"
                }
            ),
            "unloading_charge": forms.NumberInput(
                attrs={
                    "step": "0.01",
                    "min": "0"
                }
            ),
            "insurance_charge": forms.NumberInput(
                attrs={
                    "step": "0.01",
                    "min": "0"
                }
            ),
            "other_charge": forms.NumberInput(
                attrs={
                    "step": "0.01",
                    "min": "0"
                }
            ),
            "discount": forms.NumberInput(
                attrs={
                    "step": "0.01",
                    "min": "0"
                }
            ),
            "tax_percentage": forms.NumberInput(
                attrs={
                    "step": "0.01",
                    "min": "0"
                }
            ),
            "valid_until": forms.DateInput(
                attrs={
                    "type": "date"
                }
            ),
            "remarks": forms.Textarea(
                attrs={
                    "rows": 4
                }
            ),
        }        