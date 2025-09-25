from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Alert, Team, UserAlertStatus

User = get_user_model()

class AlertSerializer(serializers.ModelSerializer):
    target_users = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), many=True, required=False
    )
    target_teams = serializers.PrimaryKeyRelatedField(
        queryset=Team.objects.all(), many=True, required=False
    )

    class Meta:
        model = Alert
        fields = [
            'id', 'title', 'message', 'severity', 'delivery_type', 'start_time',
            'expiry_time', 'target_all', 'target_teams', 'target_users',
            'reminders_enabled'
        ]

class UserAlertStatusSerializer(serializers.ModelSerializer):
    alert = AlertSerializer(read_only=True)

    class Meta:
        model = UserAlertStatus
        fields = ['id', 'alert', 'is_read', 'snoozed_until']

class AnalyticsSerializer(serializers.Serializer):
    total_alerts_created = serializers.IntegerField()
    total_alerts_read = serializers.IntegerField()
    total_alerts_snoozed_today = serializers.IntegerField()
    severity_breakdown = serializers.DictField(child=serializers.IntegerField())

    def to_representation(self, instance):
        return instance