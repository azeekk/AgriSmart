from django.conf import settings
from django.db import models

class DiseaseInfo(models.Model):
    class_name = models.CharField(max_length=100, unique=True)  # must match a folder name used in training
    crop = models.CharField(max_length=60)
    disease_name = models.CharField(max_length=100)
    symptoms = models.TextField(blank=True)
    management_guidance = models.TextField(blank=True)

    def __str__(self):
        return f"{self.crop}: {self.disease_name}"

class Detection(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="detections")
    disease = models.ForeignKey(DiseaseInfo, null=True, blank=True, on_delete=models.SET_NULL)
    image = models.ImageField(upload_to="leaves/")
    predicted_class = models.CharField(max_length=100)
    confidence = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
