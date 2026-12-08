from django.views import View
from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin

from core.services.reports import get_dashboard_stats


class DashboardView(LoginRequiredMixin, View):
    template_name = "core/dashboard.html"

    def get(self, request):
        return render(request, self.template_name, get_dashboard_stats())