from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views import View
from django.core.exceptions import ValidationError
from django.contrib.auth.mixins import LoginRequiredMixin

from core.models import (
    InOutDocument,
    InventorySection,
    TransferDocument,
)
from core.forms.stock_document import (
    InOutDocumentForm,
    InOutDocumentItemFormSet,
    TransferDocumentForm,
    TransferDocumentItemFormSet,
)
from core.services.stock import (
    post_in_out_document,
    cancel_in_out_document,
    post_transfer_document,
    cancel_transfer_document,
)


# ============================================================ In / Out CRUD


class InOutDocumentListView(LoginRequiredMixin, View):
    template_name = "core/stock_templates/inout/list.html"

    def get(self, request):
        documents = (
            InOutDocument.objects
            .select_related("warehouse_section__warehouse")
            .order_by("-created")
        )
        return render(request, self.template_name, {"documents": documents})


class InOutDocumentCreateView(LoginRequiredMixin, View):
    form_class = InOutDocumentForm
    formset_class = InOutDocumentItemFormSet
    template_name = "core/stock_templates/inout/create.html"

    def get(self, request):
        return render(
            request,
            self.template_name,
            {"form": self.form_class(), "formset": self.formset_class()},
        )

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            # هنوز ذخیره نکن؛ فقط یک instance در حافظه بساز
            document = form.save(commit=False)
            formset = self.formset_class(request.POST, instance=document)
            if formset.is_valid():
                document.save()
                formset.save()
                messages.success(request, "سند ایجاد شد (پیش‌نویس).")
                return redirect("core:inout_detail", document_id=document.id)
        else:
            formset = self.formset_class(request.POST)
        return render(
            request,
            self.template_name,
            {"form": form, "formset": formset},
        )


class InOutDocumentUpdateView(LoginRequiredMixin, View):
    form_class = InOutDocumentForm
    formset_class = InOutDocumentItemFormSet
    template_name = "core/stock_templates/inout/update.html"

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.document = get_object_or_404(InOutDocument, id=kwargs["document_id"])

    def get(self, request, *args, **kwargs):
        if self.document.status != "d":
            messages.error(request, "فقط سند پیش‌نویس قابل ویرایش است.")
            return redirect("core:inout_detail", document_id=self.document.id)
        return render(
            request,
            self.template_name,
            {
                "form": self.form_class(instance=self.document),
                "formset": self.formset_class(instance=self.document),
                "document": self.document,
            },
        )

    def post(self, request, *args, **kwargs):
        if self.document.status != "d":
            messages.error(request, "فقط سند پیش‌نویس قابل ویرایش است.")
            return redirect("core:inout_detail", document_id=self.document.id)

        form = self.form_class(request.POST, instance=self.document)
        formset = self.formset_class(request.POST, instance=self.document)
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(request, "سند به‌روزرسانی شد.")
            return redirect("core:inout_detail", document_id=self.document.id)
        return render(
            request,
            self.template_name,
            {"form": form, "formset": formset, "document": self.document},
        )


class InOutDocumentDetailView(LoginRequiredMixin, View):
    template_name = "core/stock_templates/inout/detail.html"

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.document = get_object_or_404(
            InOutDocument.objects.select_related("warehouse_section__warehouse"),
            id=kwargs["document_id"],
        )

    def get(self, request, *args, **kwargs):
        items = self.document.items.select_related("product", "product__unit")
        transactions = self.document.transactions.select_related(
            "product", "warehouse_section", "created_by"
        ).order_by("-created")
        return render(
            request,
            self.template_name,
            {
                "document": self.document,
                "items": items,
                "transactions": transactions,
                "can_edit": self.document.status == "d",
                "can_post": self.document.status == "d",
                "can_cancel": self.document.status in ("d", "p"),
            },
        )


class InOutDocumentPostView(LoginRequiredMixin, View):
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.document = get_object_or_404(InOutDocument, id=kwargs["document_id"])

    def post(self, request, *args, **kwargs):
        try:
            post_in_out_document(self.document, request.user)
            messages.success(request, "سند با موفقیت ثبت شد.")
        except ValidationError as e:
            messages.error(request, e.messages[0] if e.messages else str(e))
        return redirect("core:inout_detail", document_id=self.document.id)


class InOutDocumentCancelView(LoginRequiredMixin, View):
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.document = get_object_or_404(InOutDocument, id=kwargs["document_id"])

    def post(self, request, *args, **kwargs):
        try:
            cancel_in_out_document(self.document, request.user)
            messages.success(request, "سند لغو شد.")
        except ValidationError as e:
            messages.error(request, e.messages[0] if e.messages else str(e))
        return redirect("core:inout_detail", document_id=self.document.id)


class InOutDocumentDeleteView(LoginRequiredMixin, View):
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.document = get_object_or_404(InOutDocument, id=kwargs["document_id"])

    def get(self, request, *args, **kwargs):
        return redirect("core:inout_detail", document_id=self.document.id)

    def post(self, request, *args, **kwargs):
        if self.document.status != "d":
            messages.error(request, "فقط سند پیش‌نویس قابل حذف است.")
            return redirect("core:inout_detail", document_id=self.document.id)
        self.document.delete()
        messages.success(request, "سند حذف شد.")
        return redirect("core:inout_list")


# ============================================================ Transfer CRUD


class TransferDocumentListView(LoginRequiredMixin, View):
    template_name = "core/stock_templates/transfer/list.html"

    def get(self, request):
        documents = (
            TransferDocument.objects
            .select_related(
                "from_section__warehouse",
                "to_section__warehouse",
            )
            .order_by("-created")
        )
        return render(request, self.template_name, {"documents": documents})


class TransferDocumentCreateView(LoginRequiredMixin, View):
    form_class = TransferDocumentForm
    formset_class = TransferDocumentItemFormSet
    template_name = "core/stock_templates/transfer/create.html"

    def get(self, request):
        return render(
            request,
            self.template_name,
            {"form": self.form_class(), "formset": self.formset_class()},
        )

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            document = form.save(commit=False)
            formset = self.formset_class(request.POST, instance=document)
            if formset.is_valid():
                document.save()
                formset.save()
                messages.success(request, "سند انتقال ایجاد شد (پیش‌نویس).")
                return redirect("core:transfer_detail", document_id=document.id)
        else:
            formset = self.formset_class(request.POST)
        return render(
            request,
            self.template_name,
            {"form": form, "formset": formset},
        )


class TransferDocumentUpdateView(LoginRequiredMixin, View):
    form_class = TransferDocumentForm
    formset_class = TransferDocumentItemFormSet
    template_name = "core/stock_templates/transfer/update.html"

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.document = get_object_or_404(TransferDocument, id=kwargs["document_id"])

    def get(self, request, *args, **kwargs):
        if self.document.status != "d":
            messages.error(request, "فقط سند پیش‌نویس قابل ویرایش است.")
            return redirect("core:transfer_detail", document_id=self.document.id)
        return render(
            request,
            self.template_name,
            {
                "form": self.form_class(instance=self.document),
                "formset": self.formset_class(instance=self.document),
                "document": self.document,
            },
        )

    def post(self, request, *args, **kwargs):
        if self.document.status != "d":
            messages.error(request, "فقط سند پیش‌نویس قابل ویرایش است.")
            return redirect("core:transfer_detail", document_id=self.document.id)

        form = self.form_class(request.POST, instance=self.document)
        formset = self.formset_class(request.POST, instance=self.document)
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(request, "سند انتقال به‌روزرسانی شد.")
            return redirect("core:transfer_detail", document_id=self.document.id)
        return render(
            request,
            self.template_name,
            {"form": form, "formset": formset, "document": self.document},
        )


class TransferDocumentDetailView(LoginRequiredMixin, View):
    template_name = "core/stock_templates/transfer/detail.html"

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.document = get_object_or_404(
            TransferDocument.objects.select_related(
                "from_section__warehouse",
                "to_section__warehouse",
            ),
            id=kwargs["document_id"],
        )

    def get(self, request, *args, **kwargs):
        items = self.document.items.select_related("product", "product__unit")
        transactions = self.document.transactions.select_related(
            "product", "warehouse_section", "created_by"
        ).order_by("-created")
        return render(
            request,
            self.template_name,
            {
                "document": self.document,
                "items": items,
                "transactions": transactions,
                "can_edit": self.document.status == "d",
                "can_post": self.document.status == "d",
                "can_cancel": self.document.status in ("d", "p"),
            },
        )


class TransferDocumentPostView(LoginRequiredMixin, View):
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.document = get_object_or_404(TransferDocument, id=kwargs["document_id"])

    def post(self, request, *args, **kwargs):
        try:
            post_transfer_document(self.document, request.user)
            messages.success(request, "سند انتقال ثبت شد.")
        except ValidationError as e:
            messages.error(request, e.messages[0] if e.messages else str(e))
        return redirect("core:transfer_detail", document_id=self.document.id)


class TransferDocumentCancelView(LoginRequiredMixin, View):
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.document = get_object_or_404(TransferDocument, id=kwargs["document_id"])

    def post(self, request, *args, **kwargs):
        try:
            cancel_transfer_document(self.document, request.user)
            messages.success(request, "سند انتقال لغو شد.")
        except ValidationError as e:
            messages.error(request, e.messages[0] if e.messages else str(e))
        return redirect("core:transfer_detail", document_id=self.document.id)


class TransferDocumentDeleteView(LoginRequiredMixin, View):
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.document = get_object_or_404(TransferDocument, id=kwargs["document_id"])

    def get(self, request, *args, **kwargs):
        return redirect("core:transfer_detail", document_id=self.document.id)

    def post(self, request, *args, **kwargs):
        if self.document.status != "d":
            messages.error(request, "فقط سند پیش‌نویس قابل حذف است.")
            return redirect("core:transfer_detail", document_id=self.document.id)
        self.document.delete()
        messages.success(request, "سند انتقال حذف شد.")
        return redirect("core:transfer_list")