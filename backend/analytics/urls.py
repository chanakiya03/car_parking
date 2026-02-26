from django.urls import path
from . import views

urlpatterns = [
    path('predictions/', views.occupancy_predictions, name='occupancy-predictions'),
    path('peak-hours/', views.peak_hours, name='peak-hours'),
    path('revenue/', views.revenue_analytics, name='revenue-analytics'),
    path('summary/', views.analytics_summary, name='analytics-summary'),
]
