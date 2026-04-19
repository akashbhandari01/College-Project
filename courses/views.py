from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import Http404, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, FormView, ListView, TemplateView, UpdateView

from .forms import CourseForm, LessonForm, ModuleForm, ReviewForm
from .models import Choice, Course, Enrollment, Lesson, LessonProgress, Module, Quiz, QuizAttempt, Review


class HomeView(TemplateView):
    template_name = "home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["featured_courses"] = Course.objects.select_related("instructor").annotate(
            students=Count("enrollments")
        )[:6]
        return context


class InstructorRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_instructor


class CourseOwnerMixin(InstructorRequiredMixin):
    def get_queryset(self):
        return Course.objects.filter(instructor=self.request.user)


class CourseListView(ListView):
    model = Course
    template_name = "courses/course_list.html"
    context_object_name = "courses"
    paginate_by = 9

    def get_queryset(self):
        queryset = Course.objects.select_related("instructor").annotate(students=Count("enrollments"))
        query = self.request.GET.get("q", "").strip()
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query)
                | Q(description__icontains=query)
                | Q(instructor__username__icontains=query)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["query"] = self.request.GET.get("q", "").strip()
        return context


class CourseDetailView(DetailView):
    model = Course
    template_name = "courses/course_detail.html"
    context_object_name = "course"

    def get_queryset(self):
        return Course.objects.select_related("instructor").prefetch_related(
            "modules__lessons", "reviews__user"
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        course = self.object
        context["is_enrolled"] = user.is_authenticated and Enrollment.objects.filter(user=user, course=course).exists()
        context["review_form"] = ReviewForm()
        context["can_review"] = context["is_enrolled"] and not Review.objects.filter(user=user, course=course).exists()
        return context


class EnrollCourseView(LoginRequiredMixin, View):
    def post(self, request, pk):
        course = get_object_or_404(Course, pk=pk)
        if request.user.is_instructor:
            messages.error(request, "Instructor accounts cannot enroll in courses.")
            return redirect(course)
        Enrollment.objects.get_or_create(user=request.user, course=course)
        messages.success(request, f"You are enrolled in {course.title}.")
        return redirect(course)


class ReviewCreateView(LoginRequiredMixin, View):
    def post(self, request, pk):
        course = get_object_or_404(Course, pk=pk)
        if not Enrollment.objects.filter(user=request.user, course=course).exists():
            return HttpResponseForbidden("Enroll in the course before reviewing it.")
        form = ReviewForm(request.POST)
        if form.is_valid():
            review, created = Review.objects.update_or_create(
                user=request.user,
                course=course,
                defaults=form.cleaned_data,
            )
            message = "Thanks for reviewing this course." if created else "Your review was updated."
            messages.success(request, message)
        else:
            messages.error(request, "Please enter a rating between 1 and 5.")
        return redirect(course)


class CourseCreateView(InstructorRequiredMixin, CreateView):
    model = Course
    form_class = CourseForm
    template_name = "courses/course_form.html"

    def form_valid(self, form):
        form.instance.instructor = self.request.user
        messages.success(self.request, "Course created. Add modules to build the curriculum.")
        return super().form_valid(form)


class CourseUpdateView(CourseOwnerMixin, UpdateView):
    model = Course
    form_class = CourseForm
    template_name = "courses/course_form.html"

    def form_valid(self, form):
        messages.success(self.request, "Course updated.")
        return super().form_valid(form)


class CourseDeleteView(CourseOwnerMixin, DeleteView):
    model = Course
    template_name = "courses/course_confirm_delete.html"
    success_url = reverse_lazy("users:instructor_dashboard")

    def form_valid(self, form):
        messages.success(self.request, "Course deleted.")
        return super().form_valid(form)


class ModuleCreateView(InstructorRequiredMixin, CreateView):
    model = Module
    form_class = ModuleForm
    template_name = "courses/module_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.course = get_object_or_404(Course, pk=kwargs["course_pk"], instructor=request.user)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.course = self.course
        messages.success(self.request, "Module added.")
        return super().form_valid(form)

    def get_success_url(self):
        return self.course.get_absolute_url()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["course"] = self.course
        return context


class LessonCreateView(InstructorRequiredMixin, CreateView):
    model = Lesson
    form_class = LessonForm
    template_name = "courses/lesson_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.module = get_object_or_404(Module, pk=kwargs["module_pk"], course__instructor=request.user)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.module = self.module
        messages.success(self.request, "Lesson added.")
        return super().form_valid(form)

    def get_success_url(self):
        return self.module.course.get_absolute_url()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["module"] = self.module
        return context


class LessonDetailView(LoginRequiredMixin, DetailView):
    model = Lesson
    template_name = "courses/lesson_detail.html"
    context_object_name = "lesson"

    def get_queryset(self):
        return Lesson.objects.select_related("module__course", "module__course__instructor").prefetch_related(
            "module__course__modules__lessons"
        )

    def dispatch(self, request, *args, **kwargs):
        lesson = self.get_object()
        course = lesson.module.course
        allowed = request.user == course.instructor or Enrollment.objects.filter(user=request.user, course=course).exists()
        if not allowed:
            messages.error(request, "Enroll in this course to watch lessons.")
            return redirect(course)
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["progress"] = LessonProgress.objects.filter(user=self.request.user, lesson=self.object).first()
        return context


class MarkLessonCompleteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        lesson = get_object_or_404(Lesson, pk=pk)
        if not Enrollment.objects.filter(user=request.user, course=lesson.module.course).exists():
            return HttpResponseForbidden("Only enrolled students can track progress.")
        progress, _ = LessonProgress.objects.get_or_create(user=request.user, lesson=lesson)
        progress.completed = True
        progress.save()
        messages.success(request, "Lesson marked complete.")
        return redirect(lesson)


class EnrolledStudentsView(CourseOwnerMixin, DetailView):
    model = Course
    template_name = "courses/enrolled_students.html"
    context_object_name = "course"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        enrollments = self.object.enrollments.select_related("user")
        paginator = Paginator(enrollments, 20)
        context["page_obj"] = paginator.get_page(self.request.GET.get("page"))
        return context


class QuizDetailView(LoginRequiredMixin, DetailView):
    model = Quiz
    template_name = "courses/quiz_detail.html"
    context_object_name = "quiz"

    def dispatch(self, request, *args, **kwargs):
        quiz = self.get_object()
        course = quiz.lesson.module.course
        allowed = request.user == course.instructor or Enrollment.objects.filter(user=request.user, course=course).exists()
        if not allowed:
            raise Http404
        return super().dispatch(request, *args, **kwargs)


class QuizSubmitView(LoginRequiredMixin, View):
    def post(self, request, pk):
        quiz = get_object_or_404(Quiz.objects.prefetch_related("questions__choices"), pk=pk)
        course = quiz.lesson.module.course
        if not Enrollment.objects.filter(user=request.user, course=course).exists():
            return HttpResponseForbidden("Only enrolled students can submit quizzes.")
        score = 0
        total = quiz.questions.count()
        for question in quiz.questions.all():
            selected_id = request.POST.get(f"question_{question.pk}")
            if selected_id and Choice.objects.filter(pk=selected_id, question=question, is_correct=True).exists():
                score += 1
        attempt = QuizAttempt.objects.create(user=request.user, quiz=quiz, score=score, total=total)
        messages.success(request, f"Quiz submitted. Score: {attempt.score}/{attempt.total}.")
        return redirect("courses:quiz_detail", pk=quiz.pk)
