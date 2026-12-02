from decimal import Decimal
from uuid import uuid4
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q, Sum
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from .decorators import admin_required
from .forms import RegisterForm, MedicineForm, BillForm
from .models import Profile, Medicine, Bill, BillItem

def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.create(user=user, role=Profile.STAFF)
            login(request, user)
            messages.success(request, "Account created. Welcome!")
            return redirect("dashboard")
    else:
        form = RegisterForm()
    return render(request, "store/register.html", {"form": form})

def login_view(request):
    from django.contrib.auth.forms import AuthenticationForm
    from django.contrib.auth import authenticate
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        Profile.objects.get_or_create(user=user)
        login(request, user)
        return redirect("dashboard")
    return render(request, "store/login.html", {"form": form})

@login_required
def logout_view(request):
    if request.method == "POST":
        logout(request)
        return redirect("login")
    return redirect("dashboard")

@login_required
def dashboard(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    today = timezone.localdate()
    context = {
        "is_admin": profile.is_admin,
        "medicine_count": Medicine.objects.count(),
        "bill_count": Bill.objects.count(),
        "today_sales": Bill.objects.filter(created_at__date=today).aggregate(v=Sum("total_amount"))["v"] or Decimal("0.00"),
        "low_stock_count": Medicine.objects.filter(quantity__lte=models_f("low_stock_limit")).count(),
        "expired_count": Medicine.objects.filter(expiry_date__lt=today).count(),
        "recent_bills": Bill.objects.select_related("created_by")[:5],
    }
    return render(request, "store/dashboard.html", context)

def models_f(name):
    from django.db.models import F
    return F(name)

@login_required
def medicine_list(request):
    q = request.GET.get("q", "").strip()
    medicines = Medicine.objects.all()
    if q:
        medicines = medicines.filter(Q(name__icontains=q) | Q(batch_number__icontains=q))
    return render(request, "store/medicine_list.html", {"medicines": medicines, "q": q})

@login_required
@admin_required
def medicine_add(request):
    form = MedicineForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Medicine added successfully.")
        return redirect("medicine_list")
    return render(request, "store/medicine_form.html", {"form": form, "heading": "Add Medicine"})

@login_required
@admin_required
def medicine_edit(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk)
    form = MedicineForm(request.POST or None, instance=medicine)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Medicine updated.")
        return redirect("medicine_list")
    return render(request, "store/medicine_form.html", {"form": form, "heading": "Edit Medicine"})

@login_required
@admin_required
def medicine_delete(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk)
    if request.method == "POST":
        medicine.delete()
        messages.success(request, "Medicine deleted.")
        return redirect("medicine_list")
    return render(request, "store/confirm_delete.html", {"object": medicine})

@login_required
def create_bill(request):
    medicines = Medicine.objects.filter(quantity__gt=0, expiry_date__gte=timezone.localdate())
    form = BillForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        ids = request.POST.getlist("medicine_id")
        quantities = request.POST.getlist("quantity")
        selected = []
        try:
            for med_id, qty_text in zip(ids, quantities):
                if not med_id or not qty_text:
                    continue
                qty = int(qty_text)
                if qty <= 0:
                    raise ValueError("Quantity must be greater than zero.")
                med = Medicine.objects.get(pk=med_id)
                if med.is_expired or med.quantity < qty:
                    raise ValueError(f"Insufficient stock or expired batch: {med.name}")
                selected.append((med, qty))
            if not selected:
                raise ValueError("Add at least one medicine to the bill.")
            with transaction.atomic():
                total = sum((m.price_per_unit * qty for m, qty in selected), Decimal("0.00"))
                bill = Bill.objects.create(
                    bill_number="BILL-" + uuid4().hex[:8].upper(),
                    customer_name=form.cleaned_data["customer_name"],
                    customer_phone=form.cleaned_data["customer_phone"],
                    created_by=request.user,
                    total_amount=total,
                )
                for med, qty in selected:
                    locked = Medicine.objects.select_for_update().get(pk=med.pk)
                    if locked.quantity < qty or locked.is_expired:
                        raise ValueError(f"Stock changed or batch expired: {locked.name}")
                    subtotal = locked.price_per_unit * qty
                    BillItem.objects.create(
                        bill=bill, medicine=locked, medicine_name=locked.name,
                        batch_number=locked.batch_number, quantity=qty,
                        unit_price=locked.price_per_unit, subtotal=subtotal
                    )
                    locked.quantity -= qty
                    locked.save(update_fields=["quantity"])
            return redirect("bill_detail", pk=bill.pk)
        except (ValueError, Medicine.DoesNotExist) as exc:
            messages.error(request, str(exc))
    return render(request, "store/create_bill.html", {"form": form, "medicines": medicines})

@login_required
def bill_list(request):
    bills = Bill.objects.select_related("created_by")
    if not (request.user.is_superuser or getattr(getattr(request.user, "profile", None), "is_admin", False)):
        bills = bills.filter(created_by=request.user)
    return render(request, "store/bill_list.html", {"bills": bills})

@login_required
def bill_detail(request, pk):
    bill = get_object_or_404(Bill.objects.prefetch_related("items"), pk=pk)
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if not (profile.is_admin or request.user.is_superuser) and bill.created_by_id != request.user.id:
        messages.error(request, "You cannot view this bill.")
        return redirect("bill_list")
    return render(request, "store/bill_detail.html", {"bill": bill})

@login_required
@admin_required
def user_list(request):
    from django.contrib.auth.models import User
    users = User.objects.all()
    for account in users:
        Profile.objects.get_or_create(user=account)
    users = User.objects.select_related("profile").all()
    return render(request, "store/user_list.html", {"users": users})

@login_required
@admin_required
def change_role(request, user_id):
    from django.contrib.auth.models import User
    user = get_object_or_404(User, pk=user_id)
    if request.method == "POST" and not user.is_superuser:
        profile, _ = Profile.objects.get_or_create(user=user)
        role = request.POST.get("role")
        if role in [Profile.ADMIN, Profile.STAFF]:
            profile.role = role
            profile.save()
            messages.success(request, f"Role updated for {user.username}.")
    return redirect("user_list")
