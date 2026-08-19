from django.urls import path
from . import views

urlpatterns = [
    path("create/", views.create_lr, name="create_lr"),
     path("receipt/<int:id>/",views.lr_receipt,name="lr_receipt"),
     path("tracking/",views.tracking,name="tracking"),
     path("tracking/<str:lr_number>/",views.tracking_by_qr,name="traking_by_qr"),
     path("update_tracking/",views.update_tracking,name="update_tracking"),
     path("staff/create/",views.create_staff,name="create_staff"),
     path("shipment/assign/",views.assign_shipment,name="assign_shipment"),
     path("hub/incoming/",views.hub_incoming,name="hub_incoming"),
     path("Stafflogin/",views.staff_login,name="staff_login"),
     path("login/",views.customer_login,name="customer_login"),

     path("Stafflogout/",views.staff_logout,name="staff_logout"),
     path("logout/",views.customer_logout,name="customer_logout"),
     
     path("hub/assign-delivery/",views.assign_delivery,name="assign_delivery"),
     path("delivery/worklist/",views.delivery_worklist,name="delivery_worklist"),
     path("shipment/<int:id>/timeline/",views.shipment_timeline,name="shipment_timeline"),
     path("delivery/<int:id>/otp/",views.generate_delivery_otp,name="generate_delivery_otp"),
     path("shipment-calculator/",views.shipment_calculator,name="shipment_calculator"),
]