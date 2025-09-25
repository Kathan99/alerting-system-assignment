from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from notifications.models import Team

# Get the custom user model you've configured in settings.py
User = get_user_model()

class Command(BaseCommand):
    help = 'Seeds the database with initial data for teams and users for testing.'

    def handle(self, *args, **kwargs):
        self.stdout.write('Deleting old data...')
        # Clean up old data to ensure a fresh start every time the command is run
        User.objects.all().delete()
        Team.objects.all().delete()

        self.stdout.write('Seeding new database data...')

        # --- Create Teams ---
        eng_team, _ = Team.objects.get_or_create(name='Engineering')
        marketing_team, _ = Team.objects.get_or_create(name='Marketing')

        self.stdout.write(self.style.SUCCESS(f'Successfully created team: {eng_team.name}'))
        self.stdout.write(self.style.SUCCESS(f'Successfully created team: {marketing_team.name}'))

        # --- Create Users ---

        # User 1: Belongs to the Engineering team
        user1 = User.objects.create_user(
            username='testuser1',
            password='password123',
            first_name='Alice',
            last_name='Engineer',
            team=eng_team
        )
        self.stdout.write(self.style.SUCCESS(f'Successfully created user: {user1.username} (Team: Engineering)'))

        # User 2: Belongs to the Marketing team
        user2 = User.objects.create_user(
            username='testuser2',
            password='password123',
            first_name='Bob',
            last_name='Marketer',
            team=marketing_team
        )
        self.stdout.write(self.style.SUCCESS(f'Successfully created user: {user2.username} (Team: Marketing)'))

        # User 3: Does not belong to any team
        user3 = User.objects.create_user(
            username='testuser3',
            password='password123',
            first_name='Charlie',
            last_name='General',
            team=None
        )
        self.stdout.write(self.style.SUCCESS(f'Successfully created user: {user3.username} (No Team)'))
        
        # --- Create a Superuser/Admin ---
        admin_user = User.objects.create_superuser(
            username='admin',
            password='admin123',
            email='admin@example.com'
        )
        self.stdout.write(self.style.SUCCESS(f'Successfully created admin user: {admin_user.username}'))

        self.stdout.write(self.style.SUCCESS('\nDatabase seeding complete!'))
