from django.shortcuts import render
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin

from core.models import Warehouse, WarehouseSection
from core.services.reports import get_lookup_choices, get_transactions_report


class TransactionListView(LoginRequiredMixin, View):
    template_name = "core/transaction_templates/transaction_list.html"

    def get(self, request):
        filters = {
            "warehouse": request.GET.get("warehouse") or None,
            "section": request.GET.get("section") or None,
            "product": request.GET.get("product") or None,
            "category": request.GET.get("category") or None,
            "transaction_type": request.GET.get("transaction_type") or None,
            "from_date": request.GET.get("from_date") or None,
            "to_date": request.GET.get("to_date") or None,
        }

        transactions = get_transactions_report(**filters)

        return render(
            request,
            self.template_name,
            {
                "transactions": transactions,
                "sections": WarehouseSection.objects.select_related("warehouse"),
                **get_lookup_choices(),
                "filters": filters,
            },
        )