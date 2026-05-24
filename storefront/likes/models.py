from django.db import models
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.auth.models import User

class Liked(models.Model):
    label=models.CharField(max_length=255)

class LikedItem(models.Model):
    content_type=models.ForeignKey(ContentType,on_delete=models.CASCADE)
    obect_id=models.PositiveIntegerField()
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    content_object=GenericForeignKey()