from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'base'

urlpatterns = [
    # =====================
    # Home
    # =====================
    path('', views.home, name='home'),

    # =====================
    # Authentication
    # =====================
    path('signup/', views.signup, name='signup'),
    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='registration/login.html'
        ),
        name='login'
    ),
    path('logout/', views.user_logout, name='logout'),

    # =====================
    # User Dashboard
    # =====================
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/settings/', views.profile_settings, name='profileSetting'),
    path('menu/', views.food_menu, name='food_menu'),
    path('place_order/', views.place_order, name='place_order'),
    path('view_history/', views.view_history, name='view_history'),

    # =====================
    # Admin Panel
    # =====================
    path('admin/login/', views.admin_login, name='admin_login'),
    path('admin/logout/', views.admin_logout, name='admin_logout'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),

    path('admin/accounts/', views.account_settings, name='account_settings'),
    path('admin/account/add/', views.add_account, name='add_account'),
    path(
        'admin/account/edit/<int:user_id>/',
        views.edit_account,
        name='edit_account'
    ),
    path(
        'admin/account/delete/<int:user_id>/',
        views.delete_account,
        name='delete_account'
    ),
]
