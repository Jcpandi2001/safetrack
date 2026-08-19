from django.db import models
from datetime import datetime
class Quotation(models.Model):
    customer_name=models.CharField(max_length=100)
    company_name=models.CharField(max_length=150,blank=True)
    email=models.EmailField()
    mobile=models.CharField(max_length=10)
    alt_mobile=models.CharField(max_length=10,blank=True)
    gst=models.CharField( max_length=20,blank=True)
    
    pickup_contact=models.CharField(max_length=100)
    pickup_company=models.CharField(max_length=150,blank=True)
    pickup_address=models.TextField()
    pickup_city=models.CharField(max_length=100)
    pickup_state = models.CharField(max_length=100)
    pickup_pin = models.CharField(max_length=10)
    
    delivery_contact=models.CharField(max_length=100)
    delivery_company=models.CharField(max_length=150,blank=True)
    delivery_address=models.TextField()
    delivery_city=models.CharField()
    delivery_state=models.CharField(max_length=100)
    delivery_pin=models.CharField(max_length=6)
    
    goods_type = models.CharField(max_length=100)
    goods_description = models.TextField()
    packages = models.CharField(max_length=100)
    package_type = models.CharField(max_length=50, blank=True)
    weight = models.DecimalField(max_digits=10, decimal_places=2)
    dimensions = models.CharField(max_length=100, blank=True)
    declared_value = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    transport_mode = models.CharField(max_length=20)
    service_type = models.CharField(max_length=20)
    pickup_date = models.DateField()
    delivery_date = models.DateField(null=True, blank=True)

    packaging = models.BooleanField(default=False)
    loading = models.BooleanField(default=False)
    unloading = models.BooleanField(default=False)
    insurance = models.BooleanField(default=False)
    fragile = models.BooleanField(default=False)
    temperature_controlled = models.BooleanField(default=False)
    
    notes = models.TextField(blank=True)
    document = models.FileField(upload_to="documents/", blank=True, null=True)

    confirm = models.BooleanField(default=False)
    terms = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    status_choices=[("Pending","pending"),
                    ("Quoted","Quoted"),
                    ("Accepted", "Accepted"),
                    ("Rejected", "Rejected"),
                    ("Expired", "Expired"),
                    ]
    status=models.CharField(max_length=20,choices=status_choices,default="Pending")
    quotation_number = models.CharField(max_length=20,unique=True,blank=True)
    def save(self, *args, **kwargs):

        if not self.quotation_number:
            year = datetime.now().year
            last_quotation = (
                Quotation.objects
                .exclude(quotation_number="")
                .order_by("-id")
                .first()
            )
            if last_quotation is None:
                new_number = 1
            else:
                try:
                    last_number = int(last_quotation.quotation_number[-5:])
                    new_number = last_number + 1
                except (ValueError, IndexError):
                    new_number = 1
            self.quotation_number = (
                f"QT{year}{new_number:05d}"
            )

        super().save(*args, **kwargs)    
        def __str__(self):
            return self.customer_name
    
class QuotationResponse(models.Model):

    quotation = models.OneToOneField(Quotation,on_delete=models.CASCADE,
        related_name="response"
    )
    freight_charge = models.DecimalField(max_digits=12,decimal_places=2,default=0
    )
    packaging_charge = models.DecimalField(max_digits=12,
        decimal_places=2,
        default=0
    )
    loading_charge = models.DecimalField(max_digits=12,
        decimal_places=2,
        default=0
    )
    unloading_charge = models.DecimalField(max_digits=12,
        decimal_places=2,
        default=0
    )
    insurance_charge = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    other_charge = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    discount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    tax_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0
    )
    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    remarks = models.TextField(
        blank=True
    )
    valid_until = models.DateField(
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    def save(self, *args, **kwargs):
        self.subtotal = (
            self.freight_charge + self.packaging_charge
            + self.loading_charge + self.unloading_charge
            + self.insurance_charge
            + self.other_charge
            - self.discount
        )
        self.tax_amount = (self.subtotal * self.tax_percentage / 100)
        self.total_amount = (self.subtotal + self.tax_amount)
        super().save(*args, **kwargs)
    def __str__(self):
        return f"Response for {self.quotation}"    
    
class ProformaInvoice(models.Model):

    quotation = models.OneToOneField(
        Quotation,
        on_delete=models.PROTECT,
        related_name="proforma_invoice"
    )
    invoice_number = models.CharField(
        max_length=20,
        unique=True,
        blank=True
    )
    invoice_date = models.DateField(
        auto_now_add=True
    )
    valid_until = models.DateField(
        null=True,
        blank=True
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )
    STATUS_CHOICES = [
        ("Generated", "Generated"),
        ("Accepted", "Accepted"),
        ("Cancelled", "Cancelled"),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Generated"
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    def save(self, *args, **kwargs):

        if not self.invoice_number:
            year = datetime.now().year
            last_invoice = (
                ProformaInvoice.objects
                .exclude(invoice_number="")
                .order_by("-id")
                .first()
            )
            if last_invoice is None:
                new_number = 1
            else:
                try:
                    last_number = int(last_invoice.invoice_number[-5:])
                    new_number = last_number + 1
                except (ValueError, IndexError):
                    new_number = 1
            self.invoice_number = (f"PI{year}{new_number:05d}")
        super().save(*args, **kwargs)
    def __str__(self):
        return self.invoice_number    

# Create your models here.
