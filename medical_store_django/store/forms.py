from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Medicine

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "password1", "password2"]

class MedicineForm(forms.ModelForm):
    class Meta:
        model = Medicine
        fields = ["name", "batch_number", "expiry_date", "unit", "quantity", "price_per_unit", "low_stock_limit"]
        widgets = {"expiry_date": forms.DateInput(attrs={"type": "date"})}

class BillForm(forms.Form):
    customer_name = forms.CharField(max_length=120)
    customer_phone = forms.CharField(max_length=20, required=False)
