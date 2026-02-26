from django.urls import path
from . import views

urlpatterns = [
    path('detect/', views.detect_plate, name='detect-plate'),
    path('stream/', views.video_feed, name='video-feed'),
    path('control/', views.control_camera, name='control-camera'),
    path('auto-scan/', views.auto_detect, name='auto-scan'),
]
