from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render
from . import predict as clf
from .forms import LeafForm
from .models import Detection, DiseaseInfo

def register(request):
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("home")
    return render(request, "registration/register.html", {"form": form})

@login_required
def home(request):
    form = LeafForm(request.POST or None, request.FILES or None)
    result = error = None
    if request.method == "POST" and form.is_valid():
        if not clf.model_ready():
            error = "No trained model yet. Run train.py first."
        else:
            upload = form.cleaned_data["image"]
            name, score = clf.predict(upload)
            upload.seek(0)
            sure = score >= clf.MIN_CONFIDENCE
            info = DiseaseInfo.objects.filter(class_name=name).first() if sure else None
            result = Detection.objects.create(user=request.user, image=upload, predicted_class=name,
                                              confidence=score * 100, disease=info)
            result.sure = sure
    return render(request, "home.html", {"form": form, "result": result, "error": error})

@login_required
def history(request):
    return render(request, "history.html", {"items": Detection.objects.filter(user=request.user).select_related("disease")})
