from django import forms

from .models import Demo


LANGUAGE_CHOICES = (
    ("", "Select language"),
    ("hindi", "Hindi"),
    ("marathi", "Marathi"),
)
HINDI_CATEGORY_CHOICES = (
    ("", "Select category"),
    ("general", "Hindi Demos"),
)
MARATHI_CATEGORY_CHOICES = (
    ("", "Select category"),
    ("election", "Election"),
    ("campaign", "Campaign"),
    ("loudspeaker", "Loudspeaker"),
    ("production", "Production"),
    ("events", "Events"),
)


class DemoAdminForm(forms.ModelForm):
    language = forms.ChoiceField(choices=LANGUAGE_CHOICES)
    category = forms.ChoiceField(choices=(("", "Select a language first"),))

    class Meta:
        model = Demo
        fields = ("title", "video_url", "language", "category", "is_new")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        language = self.data.get(
            self.add_prefix("language"),
            self.initial.get("language", self.instance.language if self.instance.pk else ""),
        )

        if language == "hindi":
            choices = HINDI_CATEGORY_CHOICES
        elif language == "marathi":
            choices = MARATHI_CATEGORY_CHOICES
        else:
            choices = (("", "Select a language first"),)

        current_category = self.instance.category if self.instance.pk else ""
        current_language = self.instance.language if self.instance.pk else ""
        if (
            self.instance.pk
            and language == current_language
            and current_category not in {value for value, _label in choices}
        ):
            choices += ((current_category, f"Existing category: {current_category}"),)
            self.fields["category"].widget.attrs["data-legacy-category"] = current_category

        self.fields["category"].choices = choices
