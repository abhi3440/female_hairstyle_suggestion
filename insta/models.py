from django.db import models

class FacePrediction(models.Model):
    timestamp = models.DateTimeField(auto_now_add=True)
    face_shape = models.CharField(max_length=50)
    user_ip = models.GenericIPAddressField()
    photo = models.ImageField(upload_to='uploads/', blank=True, null=True)

    def __str__(self):
        return f"{self.face_shape} - {self.timestamp}"
