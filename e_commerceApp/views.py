from django.shortcuts import render,redirect
from .models import *
from .forms import *
from django.contrib.auth import login,logout
from django.contrib import messages

def registerPage(request):

    if request.method == 'POST':
        form = CustomUserForm(request.POST)
        print(form)
        if form.is_valid():
            
            form.save()
            return redirect('login')


    form = CustomUserForm()
    context={
        'form':form,
        'form_title':'Registration Form',
        'btn':'Register',
    }

    return render(request,'auth_baseForm.html',context)


def loginPage(request):

    if request.method == 'POST':
        form = AuthForm(request, request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request,user)
            return redirect('dashboard')


    form = AuthForm()
    context={
        'form':form,
        'form_title':'Login Form',
        'btn':'Login',
    }

    return render(request,'auth_baseForm.html',context)

def logoutPage(request):
    logout(request)
    return redirect('login')

def dashboardPage(request):

    product_data = ProductManagementModel.objects.all()
    context = {
        'product_data':product_data
    }

    return render(request,'dashboard.html',context)




def customerProfilePage(request):
    try:
        user = CustomerProfileModel.objects.get(user=request.user)
    except CustomerProfileModel.DoesNotExist:
        user = CustomerProfileModel.objects.create(user=request.user)


    if request.method == 'POST':
        form = CustomerForm(request.POST,request.FILES, instance=user)
        if form.is_valid():
            form.save()
            return redirect('customer_profile')
        
    form = CustomerForm(instance=user)
    context = {
        'form':form,
        'form_title':'Customer Profile',
        'btn':'Update',
        'user':user
    }
    return render(request,'baseForm.html',context)


def adminProfilePage(request):
    try:
        user = AdminProfileModel.objects.get(user = request.user)
    except AdminProfileModel.DoesNotExist:
        user = AdminProfileModel.objects.create(user = request.user)

    if request.method == 'POST':
        form = AdminForm(request.POST,request.FILES,instance = user)
        if form.is_valid():
            form.save()
            return redirect('admin_profile')


    form = AdminForm(instance = user)
    context = {
        'form':form,
        'form_title':'Admin Profile',
        'btn':'Update',
        'user':user,
    }
    return render(request,'baseForm.html',context)


def categoryAddpage(request):
    
    try:
        user = AdminProfileModel.objects.get(user = request.user)
    except AdminProfileModel.DoesNotExist:
        user = AdminProfileModel.objects.create(user = request.user)
    
    
    if request.user.user_type == "Admin":
        if request.method == "POST":
            form = CategoryForm(request.POST,request.FILES)
            if form.is_valid():
                data = form.save(commit=False)
                data.user = user
                data.save()
    
    form = CategoryForm()
    context = {
        'form':form,
        'form_title':'Add Category',
        'btn':'Add',
    }
    return render(request,'baseForm.html',context)

def productAddPage(request):
    
    try:
        user = AdminProfileModel.objects.get(user = request.user)
    except AdminProfileModel.DoesNotExist:
        user = AdminProfileModel.objects.create(user = request.user)
    
    
    if request.user.user_type == "Admin":
        if request.method == "POST":
            form = ProductManagementForm(request.POST,request.FILES)
            if form.is_valid():
                data = form.save(commit=False)
                data.user = user
                data.save()
                return redirect("dashboard")
    
    form = ProductManagementForm()
    context = {
        'form':form,
        'form_title':'Add Product',
        'btn':'Add',
    }
    return render(request,'baseForm.html',context)

from django.contrib.auth.decorators import login_required

# Add this import at the top if not already there
from django.http import HttpResponse

def productOrderPage(request, id):
    product = ProductManagementModel.objects.get(id=id)
    try:
        user = CustomerProfileModel.objects.get(user=request.user)
    except CustomerProfileModel.DoesNotExist:
        user = CustomerProfileModel.objects.create(user=request.user)
    
    if request.user.user_type == "Customer":
        if request.method == "POST":
            form = ProductOrderForm(request.POST, request.FILES)
            if form.is_valid():
                data = form.save(commit=False)
                data.product = product
                data.customer = user
                data.save()
                messages.success(request, "Order placed Successfully!")
                return redirect('my_orders')
        else:
            form = ProductOrderForm()
    else:
        messages.error(request, "Only customers can place orders!")
        return redirect('dashboard')
    
    context = {
        'form': form,
        'form_title': 'Order Product',
        'btn': 'Place Order',
        'product': product
    }
    return render(request, 'order_form.html', context)


@login_required
def myOrdersPage(request):
    try:
        customer = CustomerProfileModel.objects.get(user=request.user)
        orders = ProductOrderModel.objects.filter(customer=customer).order_by('-id')
    except CustomerProfileModel.DoesNotExist:
        orders = []
        messages.warning(request, "Please complete your profile first!")
    
    context = {
        'orders': orders,
        'form_title': 'My Orders'
    }
    return render(request, 'my_orders.html', context)


@login_required
def allOrdersPage(request):
    if request.user.user_type == "Admin":
        try:
            admin = AdminProfileModel.objects.get(user=request.user)
            # Get all orders of products added by this admin
            orders = ProductOrderModel.objects.filter(product__user=admin).order_by('-id')
        except AdminProfileModel.DoesNotExist:
            orders = []
    else:
        messages.error(request, "Access denied!")
        return redirect('dashboard')
    
    context = {
        'orders': orders,
        'form_title': 'All Customer Orders'
    }
    return render(request, 'all_orders.html', context)


@login_required
def updateOrderStatusPage(request, id):
    if request.user.user_type == "Admin":
        order = ProductOrderModel.objects.get(id=id)
        if request.method == "POST":
            new_status = request.POST.get('order_status')
            payment_status = request.POST.get('payment_status')
            if new_status:
                order.order_status = new_status
            if payment_status:
                order.payment_status = payment_status
            order.save()
            messages.success(request, f"Order #{order.id} updated successfully!")
            return redirect('all_orders')
    else:
        messages.error(request, "Access denied!")
        return redirect('dashboard')
    
    context = {
        'order': order,
        'status_choices': ProductOrderModel.order_status,
        'payment_choices': ProductOrderModel.payment_status,
    }
    return render(request, 'update_order.html', context)


@login_required
def cancelOrderPage(request, id):
    try:
        customer = CustomerProfileModel.objects.get(user=request.user)
        order = ProductOrderModel.objects.get(id=id, customer=customer)
        if order.order_status == "Pending":
            order.delete()
            messages.success(request, "Order cancelled successfully!")
        else:
            messages.error(request, "Cannot cancel order that is already processed!")
    except ProductOrderModel.DoesNotExist:
        messages.error(request, "Order not found!")
    
    return redirect('my_orders')

def reviewPage(request,id):
    product = ProductManagementModel.objects.get(id=id)
    try:
        user = CustomerProfileModel.objects.get(user = request.user)
    except CustomerProfileModel.DoesNotExist:
        user = CustomerProfileModel.objects.create(user = request.user)
    
    
    if request.user.user_type == "Customer":
        if request.method == "POST":
            form = ReviewForm(request.POST,request.FILES)
            if form.is_valid():
                data = form.save(commit=False)
                data.product = product 
                data.customer = user
                data.save()
    
    form = ReviewForm()
    context = {
        'form':form,
        'form_title':'Review Product',
        'btn':'Submit',
    }
    return render(request,'baseForm.html',context)

def viewProductPage(request,id):
    product = ProductManagementModel.objects.get(id=id)
    context = {
        "product":product
    }
    return render(request,'order_product.html',context)