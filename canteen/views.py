from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import FoodItem, Order

def is_canteen_staff(user):
    return user.is_authenticated and (user.is_staff or user.groups.filter(name='Canteen Staff').exists())

@login_required
@user_passes_test(is_canteen_staff)
def dashboard(request):
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status='pending').count()
    preparing_orders = Order.objects.filter(status='preparing').count()
    recent_orders = Order.objects.all().order_by('-created_at')[:10]
    
    context = {
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'preparing_orders': preparing_orders,
        'recent_orders': recent_orders,
    }
    return render(request, 'canteen/dashboard.html', context)

@login_required
@user_passes_test(is_canteen_staff)
def manage_food(request):
    foods = FoodItem.objects.all()
    return render(request, 'canteen/manage_food.html', {'foods': foods})

@login_required
@user_passes_test(is_canteen_staff)
def add_food(request):
    if request.method == "POST":
        name = request.POST.get('name')
        description = request.POST.get('description')
        price = request.POST.get('price')
        category = request.POST.get('category')
        image = request.FILES.get('image')
        
        FoodItem.objects.create(
            name=name,
            description=description,
            price=price,
            category=category,
            image=image
        )
        messages.success(request, "Food item added successfully.")
        return redirect('canteen:manage_food')
    
    return render(request, 'canteen/add_food.html', {'categories': FoodItem.CATEGORY_CHOICES})

@login_required
@user_passes_test(is_canteen_staff)
def edit_food(request, food_id):
    food = get_object_or_404(FoodItem, id=food_id)
    if request.method == "POST":
        food.name = request.POST.get('name')
        food.description = request.POST.get('description')
        food.price = request.POST.get('price')
        food.category = request.POST.get('category')
        if request.FILES.get('image'):
            food.image = request.FILES.get('image')
        food.is_available = request.POST.get('is_available') == 'on'
        food.save()
        messages.success(request, "Food item updated successfully.")
        return redirect('canteen:manage_food')
    
    return render(request, 'canteen/edit_food.html', {'food': food, 'categories': FoodItem.CATEGORY_CHOICES})

@login_required
@user_passes_test(is_canteen_staff)
def manage_orders(request):
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'canteen/manage_orders.html', {'orders': orders})

@login_required
@user_passes_test(is_canteen_staff)
def update_order_status(request, order_id):
    if request.method == "POST":
        order = get_object_or_404(Order, id=order_id)
        status = request.POST.get('status')
        order.status = status
        order.save()
        messages.success(request, f"Order #{order.id} status updated to {status}.")
    return redirect('canteen:manage_orders')
