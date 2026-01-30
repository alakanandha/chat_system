from django.db import models
from django.contrib.auth.models import User

from django.conf import settings

class Room(models.Model):
    name=models.CharField(max_length=255)
    users=models.ManyToManyField(settings.AUTH_USER_MODEL)
    is_group=models.BooleanField(default=False)

    admin=models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="admin_groups"
    )

    updated_at=models.DateTimeField(auto_now=True)


class Message(models.Model):
    room=models.ForeignKey(Room,on_delete=models.CASCADE,related_name="messages")
    sender=models.ForeignKey(User,on_delete=models.CASCADE)
    content=models.TextField(blank=True)
    file=models.FileField(upload_to="chat_files/",blank=True, null=True)
    timestamp=models.DateTimeField(auto_now_add=True)
    read_by=models.ManyToManyField(User,blank=True,related_name="read_messages")

    def __str__(self):
        return f"{self.sender.username}: {self.content[:20]}"
