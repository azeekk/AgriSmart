from django.contrib import admin
from .models import Detection, DiseaseInfo

@admin.register(DiseaseInfo)
class DiseaseInfoAdmin(admin.ModelAdmin):
    list_display = ("class_name", "crop", "disease_name")

@admin.register(Detection)
class DetectionAdmin(admin.ModelAdmin):
    list_display = ("user", "predicted_class", "confidence", "created_at")
