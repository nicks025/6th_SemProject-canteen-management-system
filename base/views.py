import re
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import UserProfile
from canteen.models import FoodItem, Order, OrderItem


# ==================================================
# USER PANEL VIEWS
# ==================================================

def home(request):
    return render(request, 'home.html')


def signup(request):
    if request.method == "POST":
        username = request.POST.get('username', '').strip()
        fullname = request.POST.get('fullname', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        # -------- Validation --------
        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect('base:signup')

        if username == password:
            messages.error(request, "Username and password cannot be the same")
            return redirect('base:signup')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('base:signup')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return redirect('base:signup')

        try:
            validate_password(password)
        except ValidationError as e:
            messages.error(request, e.messages[0])
            return redirect('base:signup')

        # -------- Create User --------
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        UserProfile.objects.create(
            user=user,
            fullname=fullname,
            phone=phone,
            address=address
        )

        messages.success(request, "Account created successfully. Please login.")
        return redirect('base:login')

    return render(request, 'registration/signup.html')


@login_required
def dashboard(request):
    try:
        user_profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        user_profile = None

    orders = Order.objects.filter(user=request.user).order_by('-created_at')[:5]
    total_orders = Order.objects.filter(user=request.user).count()
    pending_orders = Order.objects.filter(user=request.user, status='pending').count()
    completed_orders = Order.objects.filter(user=request.user, status='completed').count()

    context = {
        "user_profile": user_profile,
        "recent_orders": orders,
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "completed_orders": completed_orders,
    }
    return render(request, "dashboard.html", context)


@login_required
def profile_settings(request):
    try:
        user_profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        user_profile = None

    if request.method == "POST":
        # Handle Profile Picture Upload
        if 'profile_picture' in request.FILES:
            profile_picture = request.FILES['profile_picture']
            if user_profile:
                user_profile.profile_picture = profile_picture
                user_profile.save()
                messages.success(request, "Profile picture updated successfully.")
            else:
                user_profile = UserProfile.objects.create(
                    user=request.user, 
                    profile_picture=profile_picture,
                    fullname=request.user.get_full_name() or request.user.username,
                    phone="",
                    address=""
                )
                messages.success(request, "Profile picture added successfully.")
            # No return here, allow other updates in the same request if needed

            # Handle Password Change
        if 'current_password' in request.POST:
            current_password = request.POST.get('current_password')
            new_password = request.POST.get('new_password')
            confirm_password = request.POST.get('confirm_password')

            if not request.user.check_password(current_password):
                messages.error(request, "Current password is incorrect")
                return redirect('base:profileSetting')

            if new_password != confirm_password:
                messages.error(request, "Passwords do not match")
                return redirect('base:profileSetting')

            try:
                validate_password(new_password, request.user)
            except ValidationError as e:
                messages.error(request, e.messages[0])
                return redirect('base:profileSetting')

            request.user.set_password(new_password)
            request.user.save()
            messages.success(request, "Password updated successfully. Please login again.")
            return redirect('base:login')

        # Handle Personal Info Update
        if 'update_info' in request.POST:
            fullname = request.POST.get('fullname')
            phone = request.POST.get('phone')
            address = request.POST.get('address')

            if user_profile:
                user_profile.fullname = fullname
                user_profile.phone = phone
                user_profile.address = address
                user_profile.save()
                messages.success(request, "Personal information updated successfully.")
            else:
                UserProfile.objects.create(
                    user=request.user, 
                    fullname=fullname, 
                    phone=phone, 
                    address=address
                )
                messages.success(request, "Profile created and information saved.")
            return redirect('base:profileSetting')

    return render(request, 'profile_settings.html', {
        'user_profile': user_profile
    })


@login_required
def food_menu(request):
    try:
        user_profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        user_profile = None
    
    category = request.GET.get('category')
    if category:
        foods = FoodItem.objects.filter(category=category, is_available=True)
    else:
        foods = FoodItem.objects.filter(is_available=True)

    return render(request, "food_menu.html", {
        "foods": foods, 
        "user_profile": user_profile,
        "categories": FoodItem.CATEGORY_CHOICES
    })


@login_required
def place_order(request):
    if request.method == "POST":
        food_id = request.POST.get('food_id')
        quantity = int(request.POST.get('quantity', 1))
        payment_method = request.POST.get('payment_method', 'cash')
        
        food = get_object_or_404(FoodItem, id=food_id)
        total_price = food.price * quantity
        
        order = Order.objects.create(
            user=request.user,
            total_price=total_price,
            payment_method=payment_method,
            status='pending'
        )
        OrderItem.objects.create(
            order=order,
            food_item=food,
            quantity=quantity,
            price=food.price
        )
        
        messages.success(request, f"Order placed successfully! Total: ${total_price}")
        return redirect('base:view_history')
    return redirect('base:food_menu')


@login_required
def view_history(request):
    try:
        user_profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        user_profile = None
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, "view_history.html", {"orders": orders, "user_profile": user_profile})


# ==================================================
# ADMIN PANEL VIEWS
# ==================================================

def is_admin(user):
    return user.is_authenticated and user.is_staff


def admin_login(request):
    if request.user.is_authenticated:
        logout(request)

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)
        if user and user.is_staff:
            login(request, user)
            return redirect('base:admin_dashboard')

        messages.error(request, "Invalid admin credentials")
        return redirect('base:admin_login')

    return render(request, 'admin/admin_login.html')


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    context = {
        "total_users": User.objects.count(),
        "total_foods": FoodItem.objects.count(),
        "total_orders": Order.objects.count(),
        "pending_orders": Order.objects.filter(status='pending').count(),
    }
    return render(request, "admin/admin-dashboard.html", context)


@login_required
def admin_logout(request):
    logout(request)
    messages.success(request, "Logged out successfully")
    return redirect('base:admin_login')


def user_logout(request):
    logout(request)
    return redirect('base:home')


# ==================================================
# ADMIN ACCOUNT MANAGEMENT
# ==================================================

@login_required
@user_passes_test(is_admin)
def account_settings(request):
    users = User.objects.all().order_by('id')
    return render(request, "admin/account_setting.html", {"users": users})


@login_required
@user_passes_test(is_admin)
def add_account(request):
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        is_staff = request.POST.get('is_staff') == 'true'
        is_active = request.POST.get('is_active') == 'true'

        if User.objects.filter(username=username).exists():
            return JsonResponse({'success': False, 'message': 'Username exists'})

        user = User.objects.create_user(
            username=username,
            email=email,
            password='123456'
        )
        user.is_staff = is_staff
        user.is_active = is_active
        user.save()

        return JsonResponse({'success': True})

    return JsonResponse({'success': False})


@login_required
@user_passes_test(is_admin)
def edit_account(request, user_id):
    if request.method == "POST":
        user = get_object_or_404(User, id=user_id)

        user.username = request.POST.get('username')
        user.email = request.POST.get('email')
        user.is_staff = request.POST.get('is_staff') == 'true'
        user.is_active = request.POST.get('is_active') == 'true'
        user.save()

        return JsonResponse({'success': True})

    return JsonResponse({'success': False})


@login_required
@user_passes_test(is_admin)
def delete_account(request, user_id):
    if request.method == "POST":
        user = get_object_or_404(User, id=user_id)
        user.delete()
        return JsonResponse({'success': True})

    return JsonResponse({'success': False})
