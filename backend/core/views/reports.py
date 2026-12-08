from django.shortcuts import render, get_object_or_404
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin

from core.models import Product
from core.services.reports import (
    get_lookup_choices,
    get_inout_report,
    get_product_movement,
    get_transfer_report,
)
from core.models import WarehouseSection



class InOutReportView(LoginRequiredMixin, View):
    template_name = "core/reports_templates/inout_report.html"

    def get(self, request):
        filters = {
            "document_type": request.GET.get("document_type") or None,
            "warehouse": request.GET.get("warehouse") or None,
            "section": request.GET.get("section") or None,
            "status": request.GET.get("status") or None,
            "from_date": request.GET.get("from_date") or None,
            "to_date": request.GET.get("to_date") or None,
        }
        documents = get_inout_report(**filters)
        return render(
            request,
            self.template_name,
            {
                "documents": documents,
                "filters": filters,
                **get_lookup_choices(),
            },
        )


class TransferReportView(LoginRequiredMixin, View):
    template_name = "core/reports_templates/transfer_report.html"

    def get(self, request):
        filters = {
            "from_section": request.GET.get("from_section") or None,
            "to_section": request.GET.get("to_section") or None,
            "status": request.GET.get("status") or None,
            "from_date": request.GET.get("from_date") or None,
            "to_date": request.GET.get("to_date") or None,
        }
        documents = get_transfer_report(**filters)
        return render(
            request,
            self.template_name,
            {
                "documents": documents,
                "filters": filters,
                "sections": WarehouseSection.objects.select_related("warehouse").order_by(
                    "warehouse__name", "name"
                ),
                **get_lookup_choices(),
            },
        )
        # documents = get_transfer_report(**filters)
        # return render(
        #     request,
        #     self.template_name,
        #     {
        #         "documents": documents,
        #         "filters": filters,
        #         **get_lookup_choices(),
        #     },
        


class ProductMovementReportView(LoginRequiredMixin, View):
    template_name = "core/reports_templates/product_movement.html"

    def get(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        from_date = request.GET.get("from_date") or None
        to_date = request.GET.get("to_date") or None
        transactions = get_product_movement(
            product, from_date=from_date, to_date=to_date
        )
        return render(
            request,
            self.template_name,
            {
                "product": product,
                "transactions": transactions,
                "filters": {"from_date": from_date, "to_date": to_date},
            },
        )