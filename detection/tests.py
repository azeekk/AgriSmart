from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from io import BytesIO
from PIL import Image
from .models import Detection

def leaf():
    b = BytesIO(); Image.new("RGB", (60, 60), (30, 150, 40)).save(b, "JPEG")
    return SimpleUploadedFile("leaf.jpg", b.getvalue(), "image/jpeg")

@override_settings(MEDIA_ROOT="/tmp/agrismart_test_media")
class FlowTests(TestCase):
    def setUp(self):
        call_command("loaddata", "disease_info", verbosity=0)
        self.user = get_user_model().objects.create_user("farmer", password="pw12345!")

    def test_login_required(self):
        self.assertEqual(self.client.get("/").status_code, 302)

    @patch("detection.views.clf.model_ready", return_value=True)
    @patch("detection.views.clf.predict", return_value=("Tomato___Early_blight", 0.93))
    def test_confident_result_saved_with_guidance(self, *_):
        self.client.force_login(self.user)
        r = self.client.post("/", {"image": leaf()})
        self.assertContains(r, "Early blight")
        self.assertEqual(Detection.objects.get().user, self.user)

    @patch("detection.views.clf.model_ready", return_value=True)
    @patch("detection.views.clf.predict", return_value=("Tomato___Early_blight", 0.30))
    def test_low_confidence_is_inconclusive(self, *_):
        self.client.force_login(self.user)
        self.assertContains(self.client.post("/", {"image": leaf()}), "Not sure")
        self.assertIsNone(Detection.objects.get().disease)

    def test_history_only_shows_own(self):
        other = get_user_model().objects.create_user("other", password="pw12345!")
        Detection.objects.create(user=other, image="x.jpg", predicted_class="Tomato___healthy", confidence=99)
        self.client.force_login(self.user)
        self.assertContains(self.client.get("/history/"), "No checks yet")
