from django.shortcuts import render
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponseRedirect, HttpResponse
from .models import Profile,Cart
from products.models import Coupon
import razorpay
from django.conf import settings

# Create your views here.

def login_page(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user_obj = User.objects.filter(username = email)
        if not user_obj.exists():
            messages.warning(request, 'Account not found.')
            return HttpResponseRedirect(request.path_info)
        if not user_obj[0].profile.is_email_verified:
            messages.warning(request, 'Email is not verified.')
            return HttpResponseRedirect(request.path_info)

        user_obj = authenticate(request, username=email, password=password)
        if user_obj:
            login(request, user_obj)
            messages.success(request, 'You are logged in successfully')
            return HttpResponse('logged in successfully')
        messages.warning(request, 'Invalid credentials')
        return HttpResponseRedirect(request.path_info)
    return render(request, 'accounts/login.html')

def register_page(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        user_obj = User.objects.filter(username = email)
        if user_obj.exists():
            messages.warning(request, 'Email is already taken.')
            return HttpResponseRedirect(request.path_info)
        user_obj = User.objects.create(
            first_name=first_name,
            last_name=last_name,
            email = email,
            username = email,
        )
        user_obj.set_password(password)
        user_obj.save()


        messages.success(request, 'An email has been sent to your email address')
        return HttpResponseRedirect(request.path_info)


    return render(request, 'accounts/register.html')

def activate_email(request, email_token):
    try:
        user = Profile.objects.get(email_token=email_token)
        user.is_email_verified = True
        user.save()
        messages.success(request, 'Your email has been verified successfully.')
        return HttpResponse(f"Your email has been verified successfully.")
    except Exception as e:
        messages.warning(request, 'Invalid Email token.')
        return HttpResponse(f"Invalid Email token")
    
def cart(request):
    context = {}
    try:
        context['cart'] = Cart.objects.get(is_paid=False, user=request.user)
    except Cart.DoesNotExist:
        context['cart'] = None

    if request.method == 'POST':
        # Handle cart logic here
        coupon = request.POST.get('coupon')
        coupon_obj = Coupon.objects.filter(coupon_code=coupon)
        cart_obj = Cart.objects.get(user=request.user, is_paid=False)
        
        if not coupon_obj.exists():
            messages.warning(request, 'Coupon not found.')
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
        if cart_obj.coupon:
            messages.warning(request, 'Coupon already exists.')
            return HttpResponseRedirect(request.path_info)
        if cart_obj.get_cart_total() < coupon_obj[0].minimum_amount:
            messages.warning(request, f'Minimum amount is greater than {coupon_obj[0].minimum_amount}.')
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
        if coupon_obj[0].is_expired:
            messages.warning(request, 'Coupon is expired.')
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
        cart_obj.coupon = coupon_obj[0]
        coupon_obj[0].is_expired = True
        cart_obj.save()
        messages.success(request, 'Coupon applied')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
    client = razorpay.Client(auth=(settings.KEY, settings.KEY_SECRET))
    payment = client.order.create({
        'amount': context['cart'].get_cart_total() * 100,  # Amount in paise
        'currency': 'INR',
        'payment_capture': '1',  # Auto capture
    })
    # print(payment, "------------------------------------")
    context['cart'].razor_pay_order_id = payment['id']
    context['cart'].save()
    context['payment'] = payment
    
    return render(request, 'accounts/cart.html', context=context)

def remove_coupon(request, cart_id):
        cart = Cart.objects.get(id = cart_id)
        cart.coupon = None
        cart.save()
        messages.success(request, 'Coupon removed')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

def success(request):
    order_id = request.GET.get('razorpay_order_id')
    cart = Cart.objects.get(razor_pay_order_id=order_id, is_paid=False)
    cart.is_paid = True
    cart.save()
    return HttpResponse("Payment successful")
