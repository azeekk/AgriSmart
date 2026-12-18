from django import forms

class LeafForm(forms.Form):
    image = forms.ImageField(label="Leaf photo")

    def clean_image(self):
        img = self.cleaned_data["image"]
        if img.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Choose a photo smaller than 5 MB.")
        return img
