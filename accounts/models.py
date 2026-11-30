from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

from .validators import validate_avatar_image


class ResidentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='resident_profile')
    hostel_block = models.CharField(max_length=60, default='Block C', help_text='e.g. Block C, Room 214')
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        validators=[validate_avatar_image],
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.user.username} ({self.hostel_block})'

    @property
    def initials(self):
        first = (self.user.first_name[:1] or self.user.username[:1]).upper()
        last = (self.user.last_name[:1] if self.user.last_name else '').upper()
        return f'{first}{last}' or 'R'


@receiver(post_save, sender=User)
def create_resident_profile(sender, instance, created, **kwargs):
    if created:
        ResidentProfile.objects.get_or_create(user=instance)
