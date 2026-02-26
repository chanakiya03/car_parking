from django.urls import path
from . import views

urlpatterns = [
    path('entry/auto/', views.auto_entry, name='auto-entry'),
    path('entry/manual/', views.manual_entry, name='manual-entry'),
    path('exit/', views.vehicle_exit, name='vehicle-exit'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('slots/', views.parking_grid, name='parking-grid'),
    path('vehicles/active/', views.active_vehicles, name='active-vehicles'),
]
