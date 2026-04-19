from django.contrib import admin

from .models import Choice, Course, Enrollment, Lesson, LessonProgress, Module, Question, Quiz, QuizAttempt, Review


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1


class ModuleInline(admin.StackedInline):
    model = Module
    extra = 1


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "instructor", "price", "created_at", "average_rating")
    list_filter = ("created_at", "price")
    search_fields = ("title", "description", "instructor__username")
    inlines = [ModuleInline]


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ("title", "course")
    search_fields = ("title", "course__title")
    list_filter = ("course",)
    inlines = [LessonInline]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("title", "module", "course_name")
    search_fields = ("title", "content", "module__course__title")
    list_filter = ("module__course",)

    @admin.display(description="Course")
    def course_name(self, obj):
        return obj.module.course.title


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("user", "course", "enrolled_at")
    list_filter = ("enrolled_at", "course")
    search_fields = ("user__username", "course__title")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("course", "user", "rating", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("course__title", "user__username", "comment")


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ("user", "lesson", "completed", "updated_at")
    list_filter = ("completed", "updated_at")
    search_fields = ("user__username", "lesson__title")


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 2


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("text", "quiz")
    search_fields = ("text", "quiz__title")
    inlines = [ChoiceInline]


admin.site.register(Quiz)
admin.site.register(Choice)
admin.site.register(QuizAttempt)
