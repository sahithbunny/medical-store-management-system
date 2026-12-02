from django.contrib import admin
from .models import Profile, Medicine, Bill, BillItem

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role")
    list_filter = ("role",)
    search_fields = ("user__username",)

@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ("name", "batch_number", "quantity", "price_per_unit", "expiry_date")
    search_fields = ("name", "batch_number")
    list_filter = ("expiry_date",)

class BillItemInline(admin.TabularInline):
    model = BillItem
    extra = 0

@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = ("bill_number", "customer_name", "total_amount", "created_by", "created_at")
    inlines = [BillItemInline]
