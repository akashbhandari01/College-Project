from django import forms

from .models import Course, Lesson, Module, Review


class BootstrapFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = "form-check-input"
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = "form-select"
            else:
                field.widget.attrs["class"] = "form-control"


class CourseForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Course
        fields = ("title", "description", "thumbnail", "price")
        widgets = {"description": forms.Textarea(attrs={"rows": 5})}


class ModuleForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Module
        fields = ("title",)


class LessonForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ("title", "video", "content")
        widgets = {"content": forms.Textarea(attrs={"rows": 8})}


class ReviewForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Review
        fields = ("rating", "comment")
        widgets = {
            "rating": forms.NumberInput(attrs={"min": 1, "max": 5}),
            "comment": forms.Textarea(attrs={"rows": 3, "placeholder": "Share what helped you most."}),
        }
