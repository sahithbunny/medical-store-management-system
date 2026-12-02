from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("medicines/", views.medicine_list, name="medicine_list"),
    path("medicines/add/", views.medicine_add, name="medicine_add"),
    path("medicines/<int:pk>/edit/", views.medicine_edit, name="medicine_edit"),
    path("medicines/<int:pk>/delete/", views.medicine_delete, name="medicine_delete"),
    path("bills/", views.bill_list, name="bill_list"),
    path("bills/create/", views.create_bill, name="create_bill"),
    path("bills/<int:pk>/", views.bill_detail, name="bill_detail"),
    path("users/", views.user_list, name="user_list"),
    path("users/<int:user_id>/role/", views.change_role, name="change_role"),
]
