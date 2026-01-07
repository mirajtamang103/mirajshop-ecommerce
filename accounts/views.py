from django.shortcuts import render,redirect
from django.contrib import messages
from django.contrib.auth.models import User
from core.models import Order
from .models import*
from django.template.loader import render_to_string
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.decorators import login_required
import re
from . models import Profile
from . forms import ProfileForm

# Create your views here.
def contact(request):
    return render(request,'core/contact.html')
@login_required(login_url='log_in')
def about(request):
    return render(request,'core/about.html')



def register(request):
    if request.method=='POST':
        fname=request.POST['first_name']
        lname=request.POST['last_name']
        username=request.POST['username']
        email=request.POST['email']
        password=request.POST['password']
        password1=request.POST['password1']
        street_address=request.POST['street_address']
        phone=request.POST['phone']

        if password1 == password:
            error=[]
            if CustomUserModel.objects.filter(username=username).exists():
                error.append('username already exists!!!')
        
            if CustomUserModel.objects.filter(email=email).exists():
                error.append('email already exists!!!')
                
            
            if not re.search(r"[A-Z]",password):
                error.append("password must contain atleast one upper case")
            if not re.search(r"\d",password):
                error.append("password must contain atleast one digit case")    
            try:
             
                validate_password(password)
                if  not error:

                 CustomUserModel.objects.create_user(first_name=fname,last_name=lname,email=email,password=password,username=username,street_address=street_address,phone=phone)
                 messages.success(request,'your account has been successfully registered!!!')
                 return redirect('log_in')
                else:
                    for i in error:
                        messages.error(request,i)
                    return redirect('register')    
            except ValidationError as e:
                  for i in e.messages:
                   messages.error(request,i)
            return redirect('register')
        else:
            messages.error(request,'passwords dod not match')
            return redirect('register')
        
    return render(request,'accounts/register.html')

def log_in(request):
    if request.method=='POST':
        username=request.POST['username']
        password=request.POST['password']
        remember_me=request.POST.get('remember_me')
        if not CustomUserModel.objects.filter(username=username).exists():
           messages.error(request,'username doesnt exists!!!')    
           return redirect('log_in')

        user=authenticate(username=username,password=password)

        if user is not None:
            login(request,user)
            if remember_me:
                request.session.set_expiry(120000000)
            else:
                request.session.set_expiry(0)
            next=request.POST.get('next','')
            return redirect(next if next else 'index')
        else:
            messages.error(request,"Password Invalid")
            return redirect('log_in') 
    next=request.GET.get('next','')    
    
    return render(request,'accounts/login.html',{'next':next})
def log_out(request):
    logout(request)
    return redirect('log_in')

'''
Profile Section
'''

@login_required(login_url="log_in")
def profile_dashboard(request):
    return render(request, 'profile/dashboard.html')


@login_required(login_url="log_in")
def profile(request):
    profile, created = Profile.objects.get_or_create(user = request.user)
    form = ProfileForm(instance=profile)

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')

    context = {
        'form': form
    }
    return render(request, 'profile/profile.html', context)




def my_order(request):
    if request.method == 'POST':
        phone=request.POST['phone']
        address=request.POST['address']
        cart=request.session.get('cart')
        print(cart)
        # {'5': {'userid': 4, 'product_id': 5, 'name': 'Fan', 'quantity': 3, 
        #        'price': '11400.00', 'image': '/media/images/android-chrome-192x192.png'}, 
        #        '1': {'userid': 4, 'product_id': 1, 'name': 'Miraj tamang', 'quantity': 1, 
        #              'price': '6000.00', 'image': '/media/images/shoes.jpeg'}} 
        for i in cart:
            product=cart[i]['name']
            quantity=cart[i]['quantity']
            price=cart[i]['price']
            total=float(price) * quantity
            image=cart[i]['image'] 
            order=Order(product=product,quantity=quantity,price=price,image=image,total=total,phone=phone,address=address,user=request.user)
            order.save()
        request.session['cart']={}
        return redirect('my_order')
         
         
    myorder=Order.objects.filter(user=request.user)
    context = {
        'myorder' : myorder
    }
    return render(request, 'profile/my_order.html', context)