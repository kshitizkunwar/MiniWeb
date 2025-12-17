from django.urls import path
from .views import *

urlpatterns =[
    path("",main,name="main"),
    path("login/",log_in,name="log_in"),
    path("logout/",log_out,name="log_out"),
    path("signup/",signup,name="signup"),
    path("form/",form,name="form"),
    path("table/",table,name="table"),
    path("delete/<int:id>",delete_data,name="delete_data"),
    path("product_view/<int:id>",product_view,name="product_view"),
    path("update/<int:id>",update,name="update"),
    path("productlist/",productlist,name="productlist"),
    path('products/pdf/',product_list_pdf, name='product_list_pdf'),
    path('product/<int:id>/pdf/', product_detail_pdf, name='product_detail_pdf'),
    
]