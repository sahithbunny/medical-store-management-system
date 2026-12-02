from django.conf import settings
from django.db import models
from django.utils import timezone

class Profile(models.Model):
    ADMIN = "ADMIN"
    STAFF = "STAFF"
    ROLE_CHOICES = [(ADMIN, "Admin"), (STAFF, "Staff")]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=STAFF)

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

    @property
    def is_admin(self):
        return self.role == self.ADMIN or self.user.is_superuser

class Medicine(models.Model):
    name = models.CharField(max_length=150)
    batch_number = models.CharField(max_length=80)
    expiry_date = models.DateField()
    unit = models.CharField(max_length=40, default="Strip")
    quantity = models.PositiveIntegerField(default=0)
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=2)
    low_stock_limit = models.PositiveIntegerField(default=10)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["name", "batch_number"], name="unique_medicine_batch")
        ]

    def __str__(self):
        return f"{self.name} - {self.batch_number}"

    @property
    def is_expired(self):
        return self.expiry_date < timezone.localdate()

    @property
    def is_low_stock(self):
        return self.quantity <= self.low_stock_limit

class Bill(models.Model):
    bill_number = models.CharField(max_length=20, unique=True)
    customer_name = models.CharField(max_length=120)
    customer_phone = models.CharField(max_length=20, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(default=timezone.now)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.bill_number

class BillItem(models.Model):
    bill = models.ForeignKey(Bill, related_name="items", on_delete=models.CASCADE)
    medicine = models.ForeignKey(Medicine, on_delete=models.PROTECT)
    medicine_name = models.CharField(max_length=150)
    batch_number = models.CharField(max_length=80)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"{self.medicine_name} x {self.quantity}"
