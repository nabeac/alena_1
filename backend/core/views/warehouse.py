from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views import View
from django.db.models import ProtectedError
from django.contrib.auth.mixins import LoginRequiredMixin

from core.models import Warehouse, WarehouseSection
from core.forms.warehouse import (
    WarehouseCreateUpdateForm,
    WarehouseSectionCreateUpdateForm,
)


# ------------------------------------------------------------ Warehouse CRUD


class WarehouseListView(LoginRequiredMixin, View):
    template_name = "core/warehouse_templates/warehouse/warehouse_list.html"

    def get(self, request):
        warehouses = Warehouse.objects.order_by("-created")
        return render(request, self.template_name, {"warehouses": warehouses})


class WarehouseCreateView(LoginRequiredMixin, View):
    form_class = WarehouseCreateUpdateForm
    template_name = "core/warehouse_templates/warehouse/warehouse_create.html"

    def get(self, request):
        return render(request, self.template_name, {"form": self.form_class()})

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            warehouse = form.save()
            messages.success(request, f"انبار «{warehouse.name}» ایجاد شد.")
            return redirect("core:warehouse_list")
        return render(request, self.template_name, {"form": form})


class WarehouseUpdateView(LoginRequiredMixin, View):
    form_class = WarehouseCreateUpdateForm
    template_name = "core/warehouse_templates/warehouse/warehouse_update.html"

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.warehouse = get_object_or_404(Warehouse, id=kwargs["warehouse_id"])

    def get(self, request, *args, **kwargs):
        return render(
            request,
            self.template_name,
            {"form": self.form_class(instance=self.warehouse), "warehouse": self.warehouse},
        )

    def post(self, request, *args, **kwargs):
        form = self.form_class(request.POST, instance=self.warehouse)
        if form.is_valid():
            form.save()
            messages.success(request, "انبار به‌روزرسانی شد.")
            return redirect("core:warehouse_list")
        return render(request, self.template_name, {"form": form, "warehouse": self.warehouse})


class WarehouseDeleteView(LoginRequiredMixin, View):
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.warehouse = get_object_or_404(Warehouse, id=kwargs["warehouse_id"])

    def get(self, request, *args, **kwargs):
        return redirect("core:warehouse_list")

    def post(self, request, *args, **kwargs):
        try:
            name = self.warehouse.name
            self.warehouse.delete()
            messages.success(request, f"انبار «{name}» حذف شد.")
        except ProtectedError:
            messages.error(
                request,
                "این انبار قابل حذف نیست. ابتدا بخش‌ها یا اسناد مرتبط را جابه‌جا کنید "
                "یا انبار را غیرفعال کنید.",
            )
        return redirect("core:warehouse_list")


# ------------------------------------------------------- WarehouseSection CRUD


class WarehouseSectionListView(LoginRequiredMixin, View):
    template_name = "core/warehouse_templates/section/section_list.html"

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.warehouse = get_object_or_404(Warehouse, id=kwargs["warehouse_id"])

    def get(self, request, *args, **kwargs):
        sections = self.warehouse.sections.order_by("name")
        return render(
            request,
            self.template_name,
            {"warehouse": self.warehouse, "sections": sections},
        )


class WarehouseSectionCreateView(LoginRequiredMixin, View):
    form_class = WarehouseSectionCreateUpdateForm
    template_name = "core/warehouse_templates/section/section_create.html"

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.warehouse = get_object_or_404(Warehouse, id=kwargs["warehouse_id"])

    def get(self, request, *args, **kwargs):
        return render(
            request,
            self.template_name,
            {"form": self.form_class(), "warehouse": self.warehouse},
        )

    def post(self, request, *args, **kwargs):
        form = self.form_class(request.POST)
        if form.is_valid():
            section = form.save(commit=False)
            section.warehouse = self.warehouse
            section.save()
            messages.success(request, f"بخش «{section.name}» ایجاد شد.")
            return redirect("core:warehouse_section_list", warehouse_id=self.warehouse.id)
        return render(
            request,
            self.template_name,
            {"form": form, "warehouse": self.warehouse},
        )


class WarehouseSectionUpdateView(LoginRequiredMixin, View):
    form_class = WarehouseSectionCreateUpdateForm
    template_name = "core/warehouse_templates/section/section_update.html"

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.section = get_object_or_404(WarehouseSection, id=kwargs["section_id"])

    def get(self, request, *args, **kwargs):
        return render(
            request,
            self.template_name,
            {"form": self.form_class(instance=self.section), "section": self.section},
        )

    def post(self, request, *args, **kwargs):
        form = self.form_class(request.POST, instance=self.section)
        if form.is_valid():
            form.save()
            messages.success(request, "بخش به‌روزرسانی شد.")
            return redirect(
                "core:warehouse_section_list", warehouse_id=self.section.warehouse_id
            )
        return render(
            request,
            self.template_name,
            {"form": form, "section": self.section},
        )


class WarehouseSectionDeleteView(LoginRequiredMixin, View):
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.section = get_object_or_404(WarehouseSection, id=kwargs["section_id"])

    def get(self, request, *args, **kwargs):
        return redirect(
            "core:warehouse_section_list", warehouse_id=self.section.warehouse_id
        )

    def post(self, request, *args, **kwargs):
        warehouse_id = self.section.warehouse_id
        try:
            name = self.section.name
            self.section.delete()
            messages.success(request, f"بخش «{name}» حذف شد.")
        except ProtectedError:
            messages.error(
                request,
                "این بخش قابل حذف نیست. ابتدا اسناد یا موجودی مرتبط را جابه‌جا کنید "
                "یا بخش را غیرفعال کنید.",
            )
        return redirect("core:warehouse_section_list", warehouse_id=warehouse_id)