from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import Http404
from .models import Ban, Mute, Report
from .forms import ReportForm
from chat.models import Message
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import CreateView, DetailView
from django.urls import reverse_lazy
from django.utils import timezone

class ReportDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Report
    template_name = "view_report.html"
    raise_exception = True  # show 403 instead of redirect

    def test_func(self):
        return self.request.user.is_superuser

class ReportCreateView(LoginRequiredMixin, CreateView):
    model = Report
    form_class = ReportForm
    template_name = 'create_report.html' 
    success_url = reverse_lazy('lobby') 

    def dispatch(self, request, *args, **kwargs):
        try:
            self.recipient = User.objects.get(username=self.kwargs['username'])
            return super().dispatch(request, *args, **kwargs)
        except User.DoesNotExist:
            return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['recipient'] = self.recipient   # add parameter here
        return context

    def form_valid(self, form):
        form.instance.reporter = self.request.user
        form.instance.recipient = self.recipient
        return super().form_valid(form)

@login_required
def mod_dashboard(request):
    if not request.user.is_superuser:
        raise Http404("Page not found")
    
    reports = Report.objects.all()
    print(timezone.now())
    banned_users = User.objects.filter(ban__end_time__gt=timezone.now()).distinct()
    muted_users = User.objects.filter(mute__end_time__gt=timezone.now()).distinct()

    context = {
        'reports': reports,
        'banned_users': banned_users,
        'muted_users': muted_users,
    }
    return render(request, 'mod_dashboard.html', context)

@login_required
def unban_user(request, username):
    if not request.user.is_superuser:
        raise Http404("Page not found")

    unbanned_user = User.objects.get(username=username)
    Ban.objects.filter(user=unbanned_user, end_time__gt=timezone.now()).update(end_time=timezone.now())
    return redirect(reverse_lazy('mod_dashboard'))

@login_required
def unmute_user(request, username):
    if not request.user.is_superuser:
        raise Http404("Page not found")

    unmuted_user = User.objects.get(username=username)
    Mute.objects.filter(user=unmuted_user, end_time__gt=timezone.now()).update(end_time=timezone.now())
    return redirect(reverse_lazy('mod_dashboard'))

@login_required
def resolve_report(request, pk):
    if not request.user.is_superuser:
        raise Http404("Page not found")

    
    report = Report.objects.get(pk=pk)
    report.delete()
    return redirect('/home')


@login_required
def mod_menu(request, username):
    user = User.objects.get(username=username)
    if not request.user.is_superuser or user.is_superuser:
        raise Http404("Page not found")

    return render(request, "mod_menu.html", {'user': user})


@login_required
def action_user(request, username):
    user = User.objects.get(username=username)
    if not request.user.is_superuser or user.is_superuser:
        raise Http404("Page not found")
    
    reason = request.POST['reason']
    end_time = request.POST['end_time']
    if end_time == '': end_time = None

    if 'ban' in request.POST:
        ban = Ban(user=user, reason=reason, end_time=end_time)
        ban.save()
    elif 'mute' in request.POST:
        mute = Mute(user=user, reason=reason, end_time=end_time)
        mute.save()
    return redirect('/mod/home')

@login_required
def banned(request):
    return render(request, "banned.html")