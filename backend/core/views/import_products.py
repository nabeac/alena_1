from django.shortcuts import render, redirect
from django.views import View
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin

from core.services.import_products import preview_import, confirm_import


class ProductImportView(LoginRequiredMixin, View):
    template_name = "core/import_templates/import_upload.html"

    def get(self, request):
        return render(request, self.template_name, {"preview": None})

    def post(self, request):
        action = request.POST.get("action")
        uploaded = request.FILES.get("file")

        if not uploaded:
            messages.error(request, "لطفاً یک فایل اکسل انتخاب کنید.")
            return render(request, self.template_name, {"preview": None})

        # در هر دو مرحله (preview و confirm) فایل دوباره خوانده می‌شود
        try:
            preview = preview_import(uploaded)
        except ValueError as e:
            messages.error(request, str(e))
            return render(request, self.template_name, {"preview": None})

        if action == "preview":
            return render(
                request,
                self.template_name,
                {"preview": preview, "filename": uploaded.name},
            )

        if action == "confirm":
            if preview.error_count > 0:
                messages.error(request, "فایل خطا دارد. ابتدا خطاها را اصلاح کنید.")
                return render(
                    request,
                    self.template_name,
                    {"preview": preview, "filename": uploaded.name},
                )
            try:
                created = confirm_import(preview)
                messages.success(
                    request, f"{len(created)} محصول با موفقیت وارد شد."
                )
                return redirect("core:product_list")
            except ValueError as e:
                messages.error(request, str(e))
                return render(
                    request,
                    self.template_name,
                    {"preview": preview, "filename": uploaded.name},
                )

        # action ناشناخته
        messages.error(request, "درخواست نامعتبر.")
        return render(request, self.template_name, {"preview": None})