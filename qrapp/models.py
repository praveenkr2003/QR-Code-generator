
from django.db import models

class QRCode(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(max_length=100, blank=True, null=True)
    url = models.URLField()
    created_at = models.DateTimeField(auto_now_add=True)
    qr_image = models.ImageField(upload_to='qrcodes/')

    def __str__(self):
        return self.name
