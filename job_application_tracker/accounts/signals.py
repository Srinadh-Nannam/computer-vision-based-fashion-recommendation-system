from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver
from accounts.models import UserProfile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_or_update_profile(sender, instance, **kwargs):
    UserProfile.objects.get_or_create(user=instance)
