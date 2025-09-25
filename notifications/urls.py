# notifications/urls.py

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AdminAlertViewSet, UserAlertViewSet, AnalyticsView

router = DefaultRouter()
router.register(r'admin/alerts', AdminAlertViewSet, basename='admin-alert')
router.register(r'alerts', UserAlertViewSet, basename='user-alert')

urlpatterns = [
    path('', include(router.urls)),
    path('analytics/', AnalyticsView.as_view(), name='analytics'),
]