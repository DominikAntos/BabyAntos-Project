from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('add-feeding/', views.add_feeding, name='add_feeding'),
    path('add-diaper/', views.add_diaper, name='add_diaper'),
    path('add-sleep/', views.add_sleep, name='add_sleep'),
    path('add-weight/', views.add_weight, name='add_weight'),
    path('statistics/', views.statistics, name='statistics'),
    path('inventory/', views.inventory_list, name='inventory_list'),
    path('inventory/update/<int:item_id>/', views.update_inventory, name='update_inventory'),
    path('lullaby/', views.generate_lullaby, name='generate_lullaby'),
]