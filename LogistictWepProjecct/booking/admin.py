from django.contrib import admin
from .models import LRReceipt,LRItem,PackageType,ShipmentTracking,StaffProfile,Hub
from django import forms
from django.contrib.auth.models import User

admin.site.register(LRReceipt)
admin.site.register(LRItem)
admin.site.register(PackageType)
admin.site.register(ShipmentTracking)
admin.site.register(Hub)


@admin.register(StaffProfile)
class StaffProfileAdmin(admin.ModelAdmin):
    
    list_display=("user","role",)
    list_filter=("role",)
    
    
class StaffCreateForm(forms.ModelForm):

    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)
    role = forms.ChoiceField(choices=StaffProfile.ROLE_CHOICES)
    class Meta:
        model = User
        fields = [
            "username",
            "password",
            "email",
            "first_name",
            "last_name",
        ]
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
            StaffProfile.objects.create(user=user,role=self.cleaned_data["role"])
        return user    
# Register your models here.
