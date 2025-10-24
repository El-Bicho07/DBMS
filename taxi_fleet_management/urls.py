from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from fleet import views as fleet_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('fleet.urls')),
    # optional: allow built-in views (we use our own login view below but keep logout)
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
