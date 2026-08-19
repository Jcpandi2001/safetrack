from django.shortcuts import render, redirect,get_object_or_404
from .forms import LRReceiptForm,LRTrackingForm,ShipmentTrackingForm,StaffCreateForm,ShipmentAssignmentForm,ShipmentFilterForm,CustomerLoginForm,CustomerRegistrationForm
from .models import LRReceipt,LRItem,PackageType,ShipmentTracking,StaffProfile,OTPVerification
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
import random
from django.utils import timezone
from datetime import timedelta



@login_required
def create_lr(request):
    if request.method == "POST":
        form = LRReceiptForm(request.POST)
        if form.is_valid():
            lr = form.save(commit=False)
            staff = request.user.staff_profile
            lr.booking_staff = staff
            lr.save()
            ShipmentTracking.objects.create(
                lr=lr,
                status="Booked",
                location=lr.from_hub.location,
                transport_mode=lr.transport_mode,
                remarks="Shipment booked"
            )
            items = request.POST.getlist("item")
            quantities = request.POST.getlist("quantity")
            weights = request.POST.getlist("weight")
            rates = request.POST.getlist("rate")
            charges = request.POST.getlist("charge")
            for i in range(len(items)):
                package = PackageType.objects.get(
                    id=items[i]
                )
                LRItem.objects.create(
                    lr=lr,
                    item_name=package,
                    quantity=quantities[i],
                    weight=weights[i],
                    rate=rates[i],
                    charge=charges[i]
                )
            return redirect(
                "lr_receipt",
                id=lr.id
            )
    else:
        form = LRReceiptForm()
    return render(
        request,
        "create_lr.html",
        {
            "form": form
        }
    )    
def lr_receipt(request,id):
    lr=get_object_or_404(LRReceipt,id=id)
    return render(request,'lr_receipt.html',{'lr':lr}) 

def tracking(request):
    form=LRTrackingForm()
    lr=None
    error=None
    if request.method=="POST":
        form=LRTrackingForm(request.POST)
        if form.is_valid():
            lr_number=form.cleaned_data["lr_number"]
            mobile=form.cleaned_data['mobile']
            try:
                lr=LRReceipt.objects.get(lr_number=lr_number)
                if(mobile==lr.sender_mobile or mobile==lr.receiver_mobile):
                    pass
                else:
                    lr=None
                    error="Mobile number does not match."
            except LRReceipt.DoesNotExist:
                error="LR number bot found"
                
    return render(request,"tracking.html",{
        "form":form,
        "lr":lr,
        "error":error
    })
    
def tracking_by_qr(request,lr_number):
    lr=get_object_or_404(LRReceipt,lr_number=lr_number)                    
    return render(request, "tracking.html",{
        "lr":lr
    })        
@login_required
def update_tracking(request):
    staff = request.user.staff_profile
    role = staff.role

    ROLE_STATUS_MAP = {
        "BOOKING": ["Packed"],
        "DRIVER": ["Loaded", "Hub Arrival"],
        "DELIVERY": ["Delivered"],
    }
    allowed_statuses = ROLE_STATUS_MAP.get(role, [])
    if role == "BOOKING":
        shipments = LRReceipt.objects.filter(booking_staff=staff,
                                             )

    elif role == "DRIVER":
        shipments = LRReceipt.objects.filter(driver=staff)

    elif role == "DELIVERY":
        shipments = LRReceipt.objects.filter(delivery_staff=staff)
    else:
        shipments = LRReceipt.objects.none()

        
    filter_form = ShipmentFilterForm(request.GET or None,role=role)
    if filter_form.is_valid():
        lr_number = filter_form.cleaned_data.get("lr_number")
        status = filter_form.cleaned_data.get("status")
        from_date = filter_form.cleaned_data.get("from_date")
        to_date = filter_form.cleaned_data.get("to_date")

        if lr_number:
            shipments = shipments.filter(lr_number__icontains=lr_number)
        if status:
            shipments = shipments.filter(status=status)
        if from_date:
            shipments = shipments.filter(booking_date__gte=from_date)
        if to_date:
            shipments = shipments.filter(booking_date__lte=to_date)
    

    if request.method == "POST":
        selected_lrs = request.POST.getlist("selected_lrs")
        new_status = request.POST.get("status")

        if new_status not in allowed_statuses:
            return redirect("update_tracking")
        for lr_id in selected_lrs:
            lr = get_object_or_404(
                shipments,
                id=lr_id
            )
            
            if role == "BOOKING" and new_status == "Packed":
                location = lr.from_hub.location
                transport_mode = lr.transport_mode
                vehicle_number = lr.vehicle_number
                remarks = "Shipment packed"

            elif role == "DRIVER" and new_status == "Loaded":
                location = lr.from_hub.location
                transport_mode = lr.transport_mode
                vehicle_number = lr.vehicle_number
                remarks = "Shipment loaded"

            elif role == "DRIVER" and new_status == "Hub Arrival":
                location = lr.to_hub.location
                transport_mode = lr.transport_mode
                vehicle_number = lr.vehicle_number
                remarks = "Shipment reached destination hub"
            elif role == "DELIVERY" and new_status == "Delivered":
                location = lr.to_hub.location
                transport_mode = lr.transport_mode
                vehicle_number = lr.vehicle_number
                remarks = "Shipment delivered"

            else:
                continue
            ShipmentTracking.objects.create(
                lr=lr,
                status=new_status,
                location=location,
                transport_mode=transport_mode,
                vehicle_number=vehicle_number,
                remarks=remarks
            )
            lr.status = new_status

            lr.save(update_fields=["status"])
        return redirect("update_tracking")

    return render(request,
        "update_tracking.html",
        {
            "shipments": shipments,
            "allowed_statuses": allowed_statuses,
            "role": role,
            'filter_form':filter_form
        }
    )
@login_required    
def create_staff(request):
    if not request.user.is_superuser:
        return redirect("staff_login")

    if request.method == "POST":
        form = StaffCreateForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("create_staff")
    else:
        form = StaffCreateForm()
    return render(
        request,
        "create_staff.html",
        {
            "form": form
        }
    )
@login_required
def assign_shipment(request):
    staff = request.user.staff_profile

    if staff.role != "HUB_MANAGER":
        return redirect("update_tracking")

    hub = getattr(staff,"managed_hub",None)

    if hub is None:
        return render(request,
            "assign_shipment.html",
            {
                "error": "No hub is assigned to this manager."
            }
        )

    shipments = LRReceipt.objects.filter(to_hub=hub).order_by("-id")
    filter_form = ShipmentFilterForm(request.GET or None,role="HUB_MANAGER")
    if filter_form.is_valid():

            lr_number = filter_form.cleaned_data.get("lr_number")
            status = filter_form.cleaned_data.get("status")
            from_date = filter_form.cleaned_data.get("from_date")
            to_date = filter_form.cleaned_data.get("to_date")

            if lr_number:
                shipments = shipments.filter(
                    lr_number__icontains=lr_number
                )

            if status:
                shipments = shipments.filter(
                    status=status
                )

            if from_date:
                shipments = shipments.filter(
                    booking_date__gte=from_date
                )

            if to_date:
                shipments = shipments.filter(
                    booking_date__lte=to_date
                )

    drivers = StaffProfile.objects.filter(role="DRIVER")

    if request.method == "POST":
        selected_lrs = request.POST.getlist("selected_lrs")
        driver_id = request.POST.get("driver")
        vehicle_number = request.POST.get("vehicle_number")

        if not selected_lrs:
            return render(
                request,
                "assign_shipment.html",
                {
                    "hub": hub,
                    "shipments": shipments,
                    "drivers": drivers,
                    "filter_form":filter_form,
                    "error": "Please select at least one LR."
                }
            )


        driver = get_object_or_404(
            StaffProfile,
            id=driver_id,
            role="DRIVER"
        )
        for lr_id in selected_lrs:
            lr = get_object_or_404(
                shipments,
                id=lr_id
            )
            
            lr.driver = driver
            lr.vehicle_number = vehicle_number
            lr.save(
                update_fields=[
                    "driver",
                    "vehicle_number"
                ]
            )

        return redirect(
            "assign_shipment"
        )
    return render(
        request,
        "assign_shipment.html",
        {
            "hub": hub,
            "shipments": shipments,
            "drivers": drivers,
            "filter_form":filter_form,
        }
    )
@login_required
def hub_incoming(request):

    staff = request.user.staff_profile
    if staff.role != "HUB_MANAGER":
        return redirect("update_tracking")

    hub = getattr(staff,"managed_hub",None)

    if hub is None:
        return render(request,"hub_incoming.html",
            {
                "error": "No hub is assigned to your account."
            }
        )

    shipments = LRReceipt.objects.filter(to_hub=hub).order_by("-id")
    filter_form = ShipmentFilterForm(request.GET or None,role="HUB_MANAGER")
    if filter_form.is_valid():

        lr_number = filter_form.cleaned_data.get("lr_number")
        status = filter_form.cleaned_data.get("status")
        from_date = filter_form.cleaned_data.get("from_date")
        to_date = filter_form.cleaned_data.get("to_date")
        # LR Number
        if lr_number:
            shipments = shipments.filter(lr_number__icontains=lr_number)
        # Status
        if status:shipments = shipments.filter(status=status)
        # Booking date
        if from_date:
            shipments = shipments.filter(booking_date__gte=from_date)
        if to_date:
            shipments = shipments.filter(booking_date__lte=to_date)
            
    if request.method == "POST":
        selected_lrs = request.POST.getlist("selected_lrs")

        for lr_id in selected_lrs:
            lr = get_object_or_404(shipments,id=lr_id)
            # Only Reached Hub can become Received
            if lr.status != "Hub Arrival":
                continue
            # Create tracking history
            ShipmentTracking.objects.create(
                lr=lr,
                status="Received",
                location=hub.location,
                transport_mode=lr.transport_mode,
                vehicle_number=lr.vehicle_number,
                remarks="Shipment received at destination hub"
            )
            # Update current LR status
            lr.status = "Received"
            lr.save(update_fields=["status"])
        return redirect("hub_incoming")

    expected_shipments = shipments.exclude(
        status__in=[
            "Hub Arrival",
            "Received",
            "Transferred",
            "Out for Delivery",
            "Delivered",
        ]
    )

    arrived_shipments = shipments.filter(status="Hub Arrival")

    return render(request,"hub_incoming.html",
        {
            "hub": hub,
            "shipments": shipments,
            "expected_shipments": expected_shipments,
            "arrived_shipments": arrived_shipments,
            "filter_form":filter_form,
        }
    )
@login_required
def assign_delivery(request):
    staff = request.user.staff_profile
    # Only Hub Manager
    if staff.role != "HUB_MANAGER":
        return redirect("update_tracking")
    hub = getattr(
        staff,
        "managed_hub",
        None
    )

    if hub is None:
        return render(
            request,
            "assign_delivery.html",
            {
                "error": "No hub is assigned to your account."
            }
        )

    # Only RECEIVED LRs belonging to this hub
    shipments = LRReceipt.objects.filter(to_hub=hub).order_by("-id")
    filter_form = ShipmentFilterForm(request.GET or None,role="HUB_MANAGER")

    if filter_form.is_valid():

            lr_number = filter_form.cleaned_data.get("lr_number")
            status = filter_form.cleaned_data.get("status")
            from_date = filter_form.cleaned_data.get("from_date")
            to_date = filter_form.cleaned_data.get("to_date")

            if lr_number:shipments = shipments.filter(lr_number__icontains=lr_number)

            if status:
                shipments = shipments.filter(status=status)

            if from_date:
                shipments = shipments.filter(booking_date__gte=from_date)

            if to_date:
                shipments = shipments.filter(booking_date__lte=to_date)
                
    # Delivery staff list
    delivery_staff = StaffProfile.objects.filter(role="DELIVERY")
    

    if request.method == "POST":
        selected_lrs = request.POST.getlist("selected_lrs")
        delivery_staff_id = request.POST.get("delivery_staff")
        if not delivery_staff_id:
            return redirect("assign_delivery")

        delivery_person = get_object_or_404(
            StaffProfile,
            id=delivery_staff_id,
            role="DELIVERY"
        )

        for lr_id in selected_lrs:

            lr = get_object_or_404(shipments,id=lr_id)
            # Assign delivery person
            lr.delivery_staff = delivery_person
            # Change status
            lr.status = "Out for Delivery"
            lr.save(update_fields=["delivery_staff","status"])
            # Create tracking history
            ShipmentTracking.objects.create(
                lr=lr,
                status="Out for Delivery",
                location=hub.location,
                remarks=(
                    f"Assigned to "
                    f"{delivery_person.user.username}"
                )
            )

        return redirect("assign_delivery")

    return render(
        request,
        "assign_delivery.html",
        {
            "hub": hub,
            "shipments": shipments,
            "delivery_staff": delivery_staff,
            "filter_form":filter_form,
        }
    )
@login_required
def delivery_worklist(request):

    staff = request.user.staff_profile
    if staff.role != "DELIVERY":
        return redirect("update_tracking")
    shipments = LRReceipt.objects.filter(delivery_staff=staff).order_by("-id")

    filter_form = ShipmentFilterForm(request.GET or None,role="DELIVERY")
    if filter_form.is_valid():
        lr_number = filter_form.cleaned_data.get("lr_number")
        status = filter_form.cleaned_data.get("status")
        from_date = filter_form.cleaned_data.get("from_date")
        to_date = filter_form.cleaned_data.get("to_date")

        if lr_number:
            shipments = shipments.filter(lr_number__icontains=lr_number)
        if status:
            shipments = shipments.filter(status=status)
        if from_date:
            shipments = shipments.filter(booking_date__gte=from_date)
        if to_date:
            shipments = shipments.filter(booking_date__lte=to_date)

    if request.method == "POST":
        generate_otp_id = request.POST.get("generate_otp")

        if generate_otp_id:
            lr = get_object_or_404(shipments,id=generate_otp_id)
            if lr.status != "Out for Delivery":
                return redirect(
                    "delivery_worklist"
                )
            otp = str(random.randint(100000,999999))
            # Create OTP record
            OTPVerification.objects.create(
                lr=lr,
                otp=otp,
                purpose="DELIVERY",
                expires_at=(timezone.now()+ timedelta(minutes=10))
            )

            print(f"DELIVERY OTP for {lr.lr_number}: {otp}")
            return redirect("delivery_worklist")

        verify_otp_id = request.POST.get("verify_otp")

        if verify_otp_id:

            lr = get_object_or_404(shipments,id=verify_otp_id)

            if lr.status != "Out for Delivery":
                return redirect("delivery_worklist")
            entered_otp = request.POST.get(f"otp_{lr.id}")

            if not entered_otp:
                return redirect("delivery_worklist")

            otp_record = (
                OTPVerification.objects
                .filter(
                    lr=lr,
                    purpose="DELIVERY",
                    is_verified=False
                )
                .order_by("-created_at")
                .first()
            )
            if otp_record is None:
                return redirect("delivery_worklist")

            if (otp_record.expires_at and timezone.now() > otp_record.expires_at):

                return redirect("delivery_worklist")

            if entered_otp != otp_record.otp:

                otp_record.attempts += 1
                otp_record.save(update_fields=["attempts"])
                return redirect("delivery_worklist")

            otp_record.is_verified = True
            otp_record.verified_at = timezone.now()
            otp_record.save(
                update_fields=["is_verified","verified_at"])

            ShipmentTracking.objects.create(
                lr=lr,
                status="Delivered",
                location=lr.to_hub.location,
                transport_mode=lr.transport_mode,
                vehicle_number=lr.vehicle_number,
                remarks="Shipment delivered after OTP verification"
            )
            lr.status = "Delivered"
            lr.save(update_fields=["status"])
            return redirect(
                "delivery_worklist"
            )

    return render(
        request,
        "delivery_worklist.html",
        {
            "shipments": shipments,
            "filter_form": filter_form,
        }
    )
@login_required
def shipment_timeline(request, id):
    lr = get_object_or_404(LRReceipt,id=id)
    tracking_history = ShipmentTracking.objects.filter(lr=lr).order_by("event_time")

    return render(request,
        "shipment_timeline.html",
        {
            "lr": lr,
            "tracking_history": tracking_history,
        }
    )

def staff_login(request):
    if request.user.is_authenticated:
        return redirect("update_tracking")
    if request.method == "POST":
        form = AuthenticationForm(request,
            data=request.POST
        )

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("update_tracking")
    else:
        form = AuthenticationForm()
    return render(request,
        "staff_login.html",
        {
            "form": form
        }
    )
def staff_logout(request):
    logout(request)
    return redirect("staff_login")
@login_required
def generate_delivery_otp(request, id):

    staff = request.user.staff_profile
    if staff.role != "DELIVERY":
        return redirect("update_tracking")
    lr = get_object_or_404(
        LRReceipt,
        id=id,
        delivery_staff=staff
    )

    if lr.status != "Out for Delivery":
        return redirect("delivery_worklist")
    otp = str(random.randint(100000, 999999))
    OTPVerification.objects.create(
        lr=lr,
        otp=otp,
        purpose="DELIVERY",
        expires_at=timezone.now() + timedelta(minutes=10)
    )
    print("DELIVERY OTP:", otp)

    return render(request,
        "delivery_otp.html",
        {
            "lr": lr,
        }
    )                                
def sign_in_up(request):
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "register":
            name = request.POST.get("name")
            email = request.POST.get("email")
            password = request.POST.get("password")
            if User.objects.filter(username=email).exists():
                messages.error(request,"An account with this email already exists.")
            else:
                user = User.objects.create_user(
                    username=email,
                    email=email,
                    password=password
                )
                user.first_name = name
                user.save()
                messages.success(request,"Account created successfully. Please sign in.")
        elif action == "login":
            email = request.POST.get("email")
            password = request.POST.get("password")
            user = authenticate(
                request,
                username=email,
                password=password
            )
            if user is not None:
                login(request, user)
                return redirect("customer_home")
            else:
                messages.error(request,"Invalid email or password.")
    return render(request,"sign_in_up.html")
def customer_login(request):
    login_form = CustomerLoginForm()
    register_form = CustomerRegistrationForm()
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "login":
            login_form = CustomerLoginForm(request.POST)
            if login_form.is_valid():
                email = login_form.cleaned_data["email"]
                password = login_form.cleaned_data["password"]
                user = authenticate(
                    request,
                    username=email,
                    password=password
                )
                if user is not None:
                    login(request, user)
                    return redirect("home")
                login_form.add_error(None,"Invalid email or password.")

        elif action == "register":
            register_form = CustomerRegistrationForm(request.POST)
            if register_form.is_valid():
                user = register_form.save(
                    commit=False
                )
                user.username = (register_form.cleaned_data["email"])
                user.set_password(register_form.cleaned_data["password"])
                user.save()
                return redirect("customer_login")
    return render(request,
        "sign_in_up.html",
        {
            "login_form": login_form,
            "register_form": register_form,
        }
    )
def customer_logout(request):
    logout(request)
    return redirect("customer_login")
def shipment_calculator(request):
    return render(request, "shipment_calc.html")
# Create your views here.
