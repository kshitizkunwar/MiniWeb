from django.shortcuts import render,redirect,get_object_or_404
from .models import Product
from django.http import HttpResponse
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.contrib.auth import authenticate,login,logout
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from django.contrib.auth.decorators import login_required


# Create your views here.

def log_in(request):
    if request.method == "POST":
        username=request.POST.get('username')
        password=request.POST.get('password')
        
        if not User.objects.filter(username=username).exists():
            messages.error(request,'your name is not register yet')
            return redirect('log_in')
        user=authenticate(username=username,password=password)
        
        if user is not None:
            login(request,user)
            
            next=request.POST.get("next","") 
            return redirect('main')
        else:
            messages.error(request,"password invalid")
            return redirect(next if next else "index")
        
    next=request.GET.get('next','')
    return render(request,"core/login.html",{"next":next})


def log_out(request):
    logout(request)
    return redirect('log_in')
   

def signup(request):
    if request.method == "POST":
        fname=request.POST.get('fname')
        lname=request.POST.get('lname')
        username=request.POST.get('username')
        email=request.POST.get('email')
        password=request.POST.get('password')
        conformpassword=request.POST.get('conformpassword')
        
        if password == conformpassword:
            if User.objects.filter(username=username).exists():
                messages.error(request,"username is already exists")
                return redirect("signup")
            
            if User.objects.filter(email=email).exists():
                messages.error(request,"email is already exists")
                return redirect("signup")
            try:
                validate_password(password)
                User.objects.create_user(first_name=fname,last_name=lname,username=username,email=email,password=password)
                return redirect('log_in')
            except ValidationError as e:
                for i in e.messages:
                    messages.error(request,i)
                return redirect("signup")
        else:
            messages.error(request,"you password and confirm password doesnot match !!!")
            return redirect('signup')
    return render(request,"core/signup.html")

@login_required(login_url="log_in")
def main(request):
    data=Product.objects.all()
    return render(request,"core/main.html",{"data":data})

@login_required(login_url="log_in")
def form(request):
    if not request.user.is_staff:
       messages.error(request, "Access denied. Admin only.")
       return redirect("main") 

    if request.method == "POST":
        product_name=request.POST.get('product_name')
        price=request.POST.get('price')
        category=request.POST.get('category')
        description=request.POST.get('description')
        image=request.FILES.get('image') 
        
        Product.objects.create(name=product_name,price=price,category=category,description=description,image=image)
        return redirect('main')
    return render(request,"core/form.html")

@login_required(login_url="log_in")
def table(request):
    if not request.user.is_staff:
       messages.error(request, "Access denied. Admin only.")
       return redirect("main") 
   
    data=Product.objects.filter(is_delete=False)
    return render(request,"core/table.html",{"data":data})

@login_required(login_url="log_in")
def product_view(request,id):
    if not request.user.is_staff:
       messages.error(request, "Access denied. Admin only.")
       return redirect("main") 
    product = get_object_or_404(Product, id=id)
    return render(request, "core/product_view.html", {"product": product})

def productlist(request):
    return render(request,"core/product_list.html")

@login_required(login_url="log_in")
def delete_data(request,id):
    if not request.user.is_staff:
       messages.error(request, "Access denied. Admin only.")
       return redirect("main") 
    data=Product.objects.get(id=id)
    data.is_delete=True
    data.save()
    data.delete()
    return redirect('table')

@login_required(login_url="log_in")
def update(request,id):
    if not request.user.is_staff:
       messages.error(request, "Access denied. Admin only.")
       return redirect("main") 
    data=Product.objects.get(id=id)
    if request.method == "POST":
        data.name = request.POST.get('product_name')
        data.price = request.POST.get('price')
        data.category = request.POST.get('category')
        data.description = request.POST.get('description')
        if 'image' in request.FILES:
            data.image = request.FILES['image']
        data.save()
        return redirect('table')
    return render(request,"core/update.html",{"data":data})

def render_to_pdf(template_src, context_dict={}):
    template = get_template(template_src)
    html  = template.render(context_dict)
    response = HttpResponse(content_type='application/pdf')
    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
        return HttpResponse("Error generating PDF")
    return response

@login_required(login_url="log_in")
def product_list_pdf(request):
    products = Product.objects.all()
    return render_to_pdf('core/product_pdf.html', {'products': products})

@login_required(login_url="log_in")
def product_detail_pdf(request, id):
    product = get_object_or_404(Product, id=id)
    return render_to_pdf('core/product_pdf.html', {'products': [product]})
