from django.shortcuts import render, get_object_or_404
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse

from openpyxl import Workbook
from openpyxl.styles import Font

from core.models import Product
from core.services.reports import (
    filter_inventory_sections,
    get_lookup_choices,
    get_product_section_breakdown,
    get_product_total_stock,
)


class InventoryListView(LoginRequiredMixin, View):
    template_name = "core/inventory_templates/inventory_list.html"

    def get(self, request):
        filters = {
            "warehouse": request.GET.get("warehouse") or None,
            "category": request.GET.get("category") or None,
            "status": request.GET.get("status") or None,
            "q": request.GET.get("q") or None,
        }
        sections = filter_inventory_sections(**filters)
        context = {
            "sections": sections,
            "filters": filters,
            **get_lookup_choices(),
        }
        return render(request, self.template_name, context)


class InventoryExportExcelView(LoginRequiredMixin, View):
    """خروجی اکسل از همان فیلترهای صفحه‌ی موجودی."""

    def get(self, request):
        filters = {
            "warehouse": request.GET.get("warehouse") or None,
            "category": request.GET.get("category") or None,
            "status": request.GET.get("status") or None,
            "q": request.GET.get("q") or None,
        }
        sections = filter_inventory_sections(**filters)

        wb = Workbook()
        ws = wb.active
        ws.title = "موجودی"
        ws.sheet_view.rightToLeft = True

        headers = ["محصول", "کد", "دسته‌بندی", "واحد", "انبار", "بخش", "موجودی", "حداقل", "وضعیت"]
        ws.append(headers)
        for cell in ws[1]:
            cell.font = Font(bold=True)

        status_labels = dict(
            __import__("core.models.constants", fromlist=["SECTION_STATUS"]).SECTION_STATUS
        )

        for inv in sections:
            ws.append([
                inv.product.name,
                inv.product.code,
                inv.product.category.title,
                inv.product.unit.name,
                inv.warehouse_section.warehouse.name,
                inv.warehouse_section.name,
                float(inv.quantity),
                inv.product.min_stock,
                status_labels.get(inv.status, inv.status),
            ])

        for col_idx, width in enumerate([25, 15, 20, 10, 20, 20, 10, 10, 12], start=1):
            ws.column_dimensions[chr(64 + col_idx)].width = width

        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = 'attachment; filename="inventory.xlsx"'
        wb.save(response)
        return response


class ProductInventoryDetailView(LoginRequiredMixin, View):
    """موجودی یک محصول در همه‌ی بخش‌ها."""

    template_name = "core/inventory_templates/product_inventory_detail.html"

    def get(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        return render(
            request,
            self.template_name,
            {
                "product": product,
                "sections": get_product_section_breakdown(product),
                "total": get_product_total_stock(product),
            },
        )