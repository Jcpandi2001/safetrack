from .forms import QuotationForm,QuotationResponseForm
from .models import Quotation,QuotationResponse
from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
import random
from django.utils import timezone
from datetime import timedelta
def home(request):
    return render(request,"home.html")

def quotation(request):
    form=QuotationForm()
    
    if request.method=="POST":
        print(request.POST)
        form=QuotationForm(
            request.POST,
            request.FILES
            )
        if form.is_valid():
            form.save()
            return redirect("home")  
        else:
            print(form.errors)
      
    return render(
        request,
        "Quotation.html",
        {"form":form}
    )
@login_required
def quotation_response(request, quotation_id):
    staff = request.user.staff_profile
    if staff.role != "BOOKING":
        return redirect("home")
    quotation = get_object_or_404(Quotation,id=quotation_id)
    response, created = QuotationResponse.objects.get_or_create(quotation=quotation)
    if request.method == "POST":
        form = QuotationResponseForm(request.POST,instance=response)
        if form.is_valid():
            form.save()
            quotation.status = "Quoted"
            quotation.save(update_fields=["status"])
            return redirect("quotation_detail",quotation_id=quotation.id)
    else:
        form = QuotationResponseForm(instance=response)
    return render(
        request,
        "quotation_response.html",
        {
            "quotation": quotation,
            "form": form,
        }
    )
@login_required
def quotation_list(request):
    staff = request.user.staff_profile
    if staff.role != "BOOKING":
        return redirect("home")
    quotations = (
        Quotation.objects
        .all()
        .order_by("-created_at")
    )
    return render(
        request,
        "quotation_list.html",
        {
            "quotations": quotations,
        }
    )
@login_required
def quotation_detail(request, quotation_id):
    staff = request.user.staff_profile
    if staff.role != "BOOKING":
        return redirect("home")
    quotation = get_object_or_404(
        Quotation,
        id=quotation_id
    )
    response = getattr(
        quotation,
        "response",
        None
    )
    return render(
        request,
        "quotation_detail.html",
        {
            "quotation": quotation,
            "response": response,
        }
    )
def About(request):
    return render(request, "About.html")     
# Create your views here.
