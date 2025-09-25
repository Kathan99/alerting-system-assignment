from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.conf import settings

class Team(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

class CustomUser(AbstractUser):
    team = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True)

class Alert(models.Model):
    class Severity(models.TextChoices):
        INFO = 'INFO', 'Info'
        WARNING = 'WARNING', 'Warning'
        CRITICAL = 'CRITICAL', 'Critical'
    
    # New choices for the delivery channel
    class DeliveryType(models.TextChoices):
        IN_APP = 'IN_APP', 'In-App'
        EMAIL = 'EMAIL', 'Email'
        # SMS = 'SMS', 'SMS' # Example for future extension

    title = models.CharField(max_length=200)
    message = models.TextField()
    severity = models.CharField(max_length=10, choices=Severity.choices, default=Severity.INFO)
    
    # New field to select the strategy
    delivery_type = models.CharField(
        max_length=10, 
        choices=DeliveryType.choices, 
        default=DeliveryType.IN_APP
    )

    start_time = models.DateTimeField(default=timezone.now)
    expiry_time = models.DateTimeField(null=True, blank=True)
    reminders_enabled = models.BooleanField(default=True)

    target_all = models.BooleanField(default=False, help_text="Target entire organization")
    target_teams = models.ManyToManyField(Team, blank=True)
    target_users = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, related_name='targeted_alerts')

    def __str__(self):
        return self.title

class UserAlertStatus(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    alert = models.ForeignKey(Alert, on_delete=models.CASCADE)
    is_read = models.BooleanField(default=False)
    snoozed_until = models.DateTimeField(null=True, blank=True)
    last_reminded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('user', 'alert')

    def __str__(self):
        return f"{self.user.username} - {self.alert.title}"
