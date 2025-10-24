from django.urls import path
from . import views

app_name = 'fleet'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # Vehicles
    path('vehicles/', views.vehicle_list, name='vehicle_list'),
    path('vehicles/add/', views.vehicle_create, name='vehicle_add'),
    path('vehicles/<str:pk>/', views.vehicle_detail, name='vehicle_detail'),
    path('vehicles/<str:pk>/edit/', views.vehicle_update, name='vehicle_edit'),
    path('vehicles/<str:pk>/delete/', views.vehicle_delete, name='vehicle_delete'),

    # Mechanics
    path('mechanics/', views.mechanic_list, name='mechanic_list'),
    path('mechanics/add/', views.mechanic_create, name='mechanic_add'),
    path('mechanics/<int:pk>/edit/', views.mechanic_update, name='mechanic_edit'),
    path('mechanics/<int:pk>/delete/', views.mechanic_delete, name='mechanic_delete'),

    # Services
    path('services/', views.service_list, name='service_list'),
    path('services/add/', views.service_create, name='service_add'),
    path('services/<int:pk>/edit/', views.service_update, name='service_edit'),
    path('services/<int:pk>/delete/', views.service_delete, name='service_delete'),

    # Parts
    path('parts/', views.part_list, name='part_list'),
    path('parts/add/', views.part_create, name='part_add'),
    path('parts/<int:pk>/edit/', views.part_update, name='part_edit'),
    path('parts/<int:pk>/delete/', views.part_delete, name='part_delete'),

    # Reports
    path('reports/', views.reports, name='reports'),
]
