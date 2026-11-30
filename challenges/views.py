from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, ListView

from accounts.models import User
from .forms import ChallengeForm, CommentForm
from .models import Category, Challenge, Comment


class ChallengeListView(ListView):
    model = Challenge
    template_name = "challenges/challenge_list.html"
    context_object_name = "challenges"
    paginate_by = 9

    def get_queryset(self):
        queryset = Challenge.objects.filter(
            status__in=[Challenge.Status.APPROVED, Challenge.Status.IN_PROGRESS, Challenge.Status.SOLVED]
        ).select_related("category", "created_by").prefetch_related("upvotes")
        params = self.request.GET
        if query := params.get("q", "").strip():
            queryset = queryset.filter(Q(title__icontains=query) | Q(description__icontains=query))
        if params.get("category"):
            queryset = queryset.filter(category__name=params["category"])
        if params.get("status"):
            queryset = queryset.filter(status=params["status"])
        if params.get("impact"):
            queryset = queryset.filter(impact_level=params["impact"])
        if params.get("location"):
            queryset = queryset.filter(location__icontains=params["location"])
        if params.get("sort") == "votes":
            queryset = queryset.annotate(upvotes_count=Count("upvotes")).order_by(
                "-upvotes_count", "-created_at"
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.all()
        context["filters"] = self.request.GET
        return context


class ChallengeDetailView(DetailView):
    model = Challenge
    template_name = "challenges/challenge_detail.html"
    context_object_name = "challenge"

    def get_queryset(self):
        queryset = Challenge.objects.select_related("category", "created_by").prefetch_related(
            "upvotes", "comments__author", "comments__replies__author"
        )
        if self.request.user.is_authenticated and (
            self.request.user.is_staff or self.request.user.role == User.Role.MODERATOR
        ):
            return queryset
        if self.request.user.is_authenticated:
            return queryset.filter(
                Q(status__in=[Challenge.Status.APPROVED, Challenge.Status.IN_PROGRESS, Challenge.Status.SOLVED])
                | Q(created_by=self.request.user)
            )
        return queryset.filter(
            status__in=[Challenge.Status.APPROVED, Challenge.Status.IN_PROGRESS, Challenge.Status.SOLVED]
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["comment_form"] = CommentForm()
        context["root_comments"] = self.object.comments.filter(parent__isnull=True).select_related(
            "author"
        ).prefetch_related("replies__author")
        context["has_upvoted"] = self.request.user.is_authenticated and self.object.upvotes.filter(
            pk=self.request.user.pk
        ).exists()
        return context

    def post(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("accounts:login")
        self.object = self.get_object()
        form = CommentForm(request.POST)
        parent_id = request.POST.get("parent_id")
        parent = None
        if parent_id:
            parent = get_object_or_404(Comment, pk=parent_id, challenge=self.object, parent__isnull=True)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.author = request.user
            comment.challenge = self.object
            comment.parent = parent
            comment.save()
            messages.success(request, "Your comment has been posted.")
            return redirect(self.object.get_absolute_url())
        return self.render_to_response(self.get_context_data(comment_form=form))


class ChallengeCreateView(LoginRequiredMixin, CreateView):
    model = Challenge
    form_class = ChallengeForm
    template_name = "challenges/challenge_form.html"
    success_url = reverse_lazy("challenges:list")

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        form.instance.status = Challenge.Status.PENDING
        messages.success(self.request, "Your challenge is submitted for moderator review.")
        return super().form_valid(form)


class UpvoteToggleView(LoginRequiredMixin, View):
    def post(self, request, pk):
        challenge = get_object_or_404(
            Challenge.objects.exclude(status__in=[Challenge.Status.PENDING, Challenge.Status.REJECTED]),
            pk=pk,
        )
        if challenge.upvotes.filter(pk=request.user.pk).exists():
            challenge.upvotes.remove(request.user)
            upvoted = False
        else:
            challenge.upvotes.add(request.user)
            upvoted = True
        return JsonResponse({"upvoted": upvoted, "count": challenge.upvotes.count()})


class ChallengeModerationView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        user = self.request.user
        return user.is_staff or user.role == User.Role.MODERATOR

    def post(self, request, pk, action):
        challenge = get_object_or_404(Challenge, pk=pk, status=Challenge.Status.PENDING)
        if action == "approve":
            challenge.status = Challenge.Status.APPROVED
            messages.success(request, "Challenge approved.")
        elif action == "reject":
            challenge.status = Challenge.Status.REJECTED
            messages.success(request, "Challenge rejected.")
        else:
            return redirect("challenges:detail", pk=pk)
        challenge.save(update_fields=["status"])
        return redirect("challenges:detail", pk=pk)
