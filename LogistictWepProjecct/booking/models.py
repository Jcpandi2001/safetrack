from django.db import models
import uuid
from datetime import datetime
import qrcode
from io import BytesIO
from django.core.files import File
from django.core.files.base import ContentFile
from django.contrib.auth.models import User


class LRReceipt(models.Model):
    

    # Sender Information
    sender_name = models.CharField(max_length=100)
    sender_mobile = models.CharField(max_length=10)
    sender_address = models.TextField()

    # Receiver Information
    receiver_name = models.CharField(max_length=100)
    receiver_mobile = models.CharField(max_length=10)
    receiver_address = models.TextField()

    # Route Information
    from_city = models.CharField(max_length=100)
    to_city = models.CharField(max_length=100)
    from_hub = models.ForeignKey("Hub",
                on_delete=models.PROTECT,
                related_name="outgoing_shipments",
                null=True,
                blank=True)

    to_hub = models.ForeignKey("Hub",
                on_delete=models.PROTECT,
                related_name="incoming_shipments",
                null=True,
                blank=True)

    # Shipment Information
    goods_name = models.CharField(max_length=100)
    quantity = models.PositiveIntegerField()
    weight = models.DecimalField(max_digits=10, decimal_places=2)

    TRANSPORT_CHOICES = [
        ("Road", "Road"),
        ("Train", "Train"),
        ("Air", "Air"),
        ("Ship", "Ship"),
    ]

    transport_mode = models.CharField(
        max_length=20,
        choices=TRANSPORT_CHOICES
    )

    freight_charge = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    booking_date = models.DateField(auto_now_add=True)
    
    lr_number = models.CharField(
            max_length=20,
            unique=True,
            blank=True
        )
    
    verification_code = models.UUIDField(
            default=uuid.uuid4,
            editable=False,
            unique=True
        )
    
    STATUS_CHOICES = [
                        ("Booked", "Booked"),
                        ("Packed", "Packed"),
                        ("Loaded", "Loaded"),
                        ("Hub Arrival", "Reached Hub"),
                        ("Received", "Received"),
                        ("Transferred", "Transferred"),
                        ("Out for Delivery", "Out for Delivery"),
                        ("Delivered", "Delivered"),
                    ]
    
    status = models.CharField(
            max_length=30,
            choices=STATUS_CHOICES,
            default="Booked"
        )
    qr_code = models.ImageField(
                    upload_to="qr_codes/",
                    blank=True,
                    null=True
                )
    booking_staff = models.ForeignKey("StaffProfile",
                    on_delete=models.SET_NULL,
                    null=True,
                    blank=True,
                    related_name="booked_shipments"
                )

    driver = models.ForeignKey("StaffProfile",
                    on_delete=models.SET_NULL,
                    null=True,
                    blank=True,
                    related_name="driver_shipments"
                )
    vehicle_number = models.CharField(max_length=50,blank=True)

    delivery_staff = models.ForeignKey("StaffProfile",
                        on_delete=models.SET_NULL,
                        null=True,
                        blank=True,
                        related_name="delivery_shipments"
                    )
    def save(self, *args, **kwargs):

            if not self.lr_number:
                year = datetime.now().year
                last_lr = (
                    LRReceipt.objects
                    .exclude(lr_number="")
                    .order_by("-id")
                    .first()
                )
                if last_lr is None:
                    new_number = 1
                else:
                    try:
                        last_number = int(last_lr.lr_number[-5:])
                        new_number = last_number + 1

                    except (ValueError, IndexError):                     
                        new_number = 1
                self.lr_number = f"LR{year}{new_number:05d}"
            super().save(*args, **kwargs)
            
            if not self.qr_code:
                qr_data = f"http://127.0.0.1:8000/tracking/{self.lr_number}/"
                qr = qrcode.make(qr_data)
                buffer = BytesIO()
                qr.save(buffer, format="PNG")
                self.qr_code.save(
                    f"{self.lr_number}.png",
                    ContentFile(buffer.getvalue()),
                    save=False
                )
                super().save(update_fields=["qr_code"])
                

    def __str__(self):
        return f"{self.sender_name} → {self.receiver_name}"

class PackageType(models.Model):
    package_name = models.CharField(max_length=100,unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.package_name        

    
class LRItem(models.Model):
    lr=models.ForeignKey("LRReceipt", on_delete=models.CASCADE,related_name="items")
    
    ITEM_CHOICES=[('CottonBox','CottonBox'),
                  ('PolyBag','PolyBag'),
                  ('WoodenBox','WoodenBox'),
                  ('PlasticDrum','PlasticDrum'),
                  ('Drum','Drum')]
    
    item_name=models.ForeignKey(PackageType,on_delete=models.PROTECT)
    quantity=models.PositiveIntegerField()
    weight=models.DecimalField(max_digits=10, decimal_places=2)
    rate=models.DecimalField(max_digits=10, decimal_places=2,default=10)
    charge=models.DecimalField(max_digits=10, decimal_places=2)
    def __str__(self):
        return f"{self.lr.lr_number}-{self.item_name}"
class ShipmentTracking(models.Model):

    STATUS_CHOICES = [
        ("Booked", "Booked"),
        ("Packed", "Packed"),
        ("Loaded", "Loaded to Truck"),
        ("Hub Arrival", "Reached Hub"),
        ("Transferred", "Transferred"),
        ("Out for Delivery", "Out for Delivery"),
        ("Delivered", "Delivered"),
    ]
    lr = models.ForeignKey(LRReceipt,
        on_delete=models.CASCADE,
        related_name="tracking_events"
    )

    status = models.CharField(max_length=50,choices=STATUS_CHOICES)
    location = models.CharField(max_length=100,blank=True)
    transport_mode = models.CharField(max_length=20,blank=True)
    vehicle_number = models.CharField(max_length=30,blank=True)
    remarks = models.TextField(blank=True)
    event_time = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.lr.lr_number} - {self.status}"
    
class StaffProfile(models.Model):
    ROLE_CHOICES = [
        ("BOOKING", "Booking Staff"),
        ("DRIVER", "Driver"),
        ("HUB_MANAGER", "Hub Manager"),
        ("DELIVERY", "Delivery Staff"),
    ]

    user = models.OneToOneField(User,on_delete=models.CASCADE,related_name="staff_profile")
    role = models.CharField(max_length=30,choices=ROLE_CHOICES)

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"
class Hub(models.Model):

    hub_name = models.CharField(max_length=100,unique=True)
    location = models.CharField(max_length=100)
    manager = models.OneToOneField(
        StaffProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="managed_hub"
    )

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.hub_name 
class OTPVerification(models.Model):

    lr = models.ForeignKey(
        "LRReceipt",
        on_delete=models.CASCADE,
        related_name="otp_verifications"
    )

    otp = models.CharField(max_length=6)
    purpose = models.CharField(max_length=50)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    verified_at = models.DateTimeField(null=True,blank=True)
    expires_at = models.DateTimeField(null=True,blank=True)
    attempts = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.lr.lr_number} - {self.purpose}"       
       
# Create your models here.
