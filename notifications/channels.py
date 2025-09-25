from abc import ABC, abstractmethod
from django.core.mail import send_mail
from django.conf import settings

class NotificationChannel(ABC):
    """
    The ABSTRACT STRATEGY class.
    It defines the `send` method that all concrete notification channels must implement.
    This is the contract that ensures our system can treat all channels uniformly.
    """
    @abstractmethod
    def send(self, user, alert):
        """Sends a notification to a given user for a given alert."""
        pass

# --- Concrete Strategies ---

class InAppChannel(NotificationChannel):
    """
    A CONCRETE STRATEGY for sending in-app notifications.
    
    """
    def send(self, user, alert):
        # In a real application, this might create a record in a Notification table
        # or use a WebSocket to push a message to the user's browser.
        print(f"  -> (IN-APP) Notifying {user.username} about: {alert.title}")
        return True # Assume success for simulation

class EmailChannel(NotificationChannel):
    """
    A CONCRETE STRATEGY for sending notifications via email.
    """
    def send(self, user, alert):
        if not user.email:
            print(f"  -> (EMAIL) FAILED: User {user.username} has no email address.")
            return False

        print(f"  -> (EMAIL) Sending email to {user.email} about: {alert.title}")
        try:
            # Note: For this to work, you must configure email settings in settings.py
            # For testing, you can use Django's console email backend.
            send_mail(
                subject=f"[{alert.severity}] Notification: {alert.title}",
                message=alert.message,
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com'),
                recipient_list=[user.email],
                fail_silently=False,
            )
            return True
        except Exception as e:
            print(f"  -> (EMAIL) FAILED to send email to {user.username}: {e}")
            return False

# --- Strategy Factory ---

def get_channel(channel_name):
    """
    A simple factory function that returns an instance of the requested channel strategy.
    This decouples the reminder script from knowing how to construct each channel object.
    """
    if channel_name == 'IN_APP':
        return InAppChannel()
    elif channel_name == 'EMAIL':
        return EmailChannel()
    # To add SMS:
    # elif channel_name == 'SMS':
    #     return SMSChannel()
    return None
