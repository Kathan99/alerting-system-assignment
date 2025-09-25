# notifications/views.py

from django.utils import timezone
from django.db.models import Q, Count
from django.contrib.auth import get_user_model
from rest_framework import viewsets, permissions, views, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Alert, UserAlertStatus
from .serializers import AlertSerializer, UserAlertStatusSerializer, AnalyticsSerializer

User = get_user_model()

class AdminAlertViewSet(viewsets.ModelViewSet):
    """API for Admins to manage alerts."""
    queryset = Alert.objects.all().order_by('-start_time')
    serializer_class = AlertSerializer
    permission_classes = [permissions.AllowAny] # Use IsAdminUser in production

class UserAlertViewSet(viewsets.ReadOnlyModelViewSet):
    """API for End-Users to view and interact with their alerts."""
    serializer_class = UserAlertStatusSerializer
    permission_classes = [permissions.AllowAny] # Use IsAuthenticated in production

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            user = User.objects.first() # Fallback for demo
        if not user:
            return UserAlertStatus.objects.none()

        active_alerts = Alert.objects.filter(
            start_time__lte=timezone.now()
        ).filter(
            Q(expiry_time__gte=timezone.now()) | Q(expiry_time__isnull=True)
        )

        team_filter = Q(target_teams=user.team) if user.team else Q()
        targeted_alerts = active_alerts.filter(
            Q(target_all=True) | team_filter | Q(target_users=user)
        ).distinct()

        for alert in targeted_alerts:
            UserAlertStatus.objects.get_or_create(user=user, alert=alert)

        return UserAlertStatus.objects.filter(user=user, alert__in=targeted_alerts)

    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        user_alert_status = self.get_object()
        user_alert_status.is_read = True
        user_alert_status.save()
        return Response({'status': 'alert marked as read'})

    @action(detail=True, methods=['post'])
    def snooze(self, request, pk=None):
        user_alert_status = self.get_object()
        end_of_day = timezone.now().replace(hour=23, minute=59, second=59)
        user_alert_status.snoozed_until = end_of_day
        user_alert_status.save()
        return Response({'status': f'alert snoozed until {end_of_day}'})

class AnalyticsView(views.APIView):
    """Read-only endpoint for aggregated alert metrics."""
    permission_classes = [permissions.AllowAny] # Use IsAdminUser in production

    def get(self, request, *args, **kwargs):
        total_alerts_created = Alert.objects.count()
        total_alerts_read = UserAlertStatus.objects.filter(is_read=True).count()
        total_alerts_snoozed_today = UserAlertStatus.objects.filter(snoozed_until__gte=timezone.now()).count()
        severity_breakdown = Alert.objects.values('severity').annotate(count=Count('severity')).order_by()
        
        data = {
            'total_alerts_created': total_alerts_created,
            'total_alerts_read': total_alerts_read,
            'total_alerts_snoozed_today': total_alerts_snoozed_today,
            'severity_breakdown': {item['severity']: item['count'] for item in severity_breakdown},
        }
        serializer = AnalyticsSerializer(instance=data)
        return Response(serializer.data)