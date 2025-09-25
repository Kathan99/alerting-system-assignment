from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db.models import Q
from datetime import timedelta
from notifications.models import UserAlertStatus
from notifications.channels import get_channel # Import the strategy factory

class Command(BaseCommand):
    help = 'Sends reminders for active alerts using the appropriate channel strategy.'

    def handle(self, *args, **kwargs):
        now = timezone.now()
        self.stdout.write(f'Running reminder check at {now}...')
        
        # The query to find who needs a reminder is unchanged.
        # We use select_related to efficiently fetch related user and alert objects.
        eligible_statuses = UserAlertStatus.objects.select_related('alert', 'user').filter(
            Q(alert__expiry_time__gte=now) | Q(alert__expiry_time__isnull=True),
            Q(snoozed_until__lt=now) | Q(snoozed_until__isnull=True),
            Q(last_reminded_at__lte=now - timedelta(hours=2)) | Q(last_reminded_at__isnull=True)
            is_read=False,
            alert__reminders_enabled=True,
            alert__start_time__lte=now,
            
        )

        if not eligible_statuses:
            self.stdout.write('No reminders to send.')
            return

        sent_count = 0
        for status in eligible_statuses:
            # --- STRATEGY PATTERN IN ACTION ---
            
            # 1. Get the strategy name from the alert.
            channel_name = status.alert.delivery_type
            
            # 2. Use the factory to get the correct strategy object.
            channel = get_channel(channel_name)

            if channel:
                # 3. Execute the strategy. This script doesn't know how the notification
                #    is being sent, only that it is being sent.
                success = channel.send(user=status.user, alert=status.alert)
                if success:
                    status.last_reminded_at = now
                    sent_count += 1
            else:
                self.stdout.write(self.style.WARNING(f"  -> Channel '{channel_name}' not found or implemented."))
        
        # Efficiently update the database only for reminders that were sent successfully.
        successful_statuses = [s for s in eligible_statuses if s.last_reminded_at is not None]
        if successful_statuses:
            UserAlertStatus.objects.bulk_update(successful_statuses, ['last_reminded_at'])
        
        self.stdout.write(self.style.SUCCESS(f'Successfully sent {sent_count} reminders.'))