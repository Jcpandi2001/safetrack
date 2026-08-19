from django.urls import path
from .import views

urlpatterns=[
    
    path("",views.home,name="home"),
    path("quo/",views.quotation,name="quo"),
    path("About/",views.About,name="About"),
    path("quotation/<int:quotation_id>/response/",views.quotation_response,name="quotation_response"),
    path("quotationlist/",views.quotation_list,name="quotation_list"),
    path("quotation/<int:quotation_id>/",views.quotation_detail,name="quotation_detail"),
]