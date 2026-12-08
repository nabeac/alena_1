from django import forms
from core.models import Warehouse, WarehouseSection


class WarehouseCreateUpdateForm(forms.ModelForm):
    class Meta:
        model = Warehouse
        fields = ["name", "code", "description", "is_primary", "is_active"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }

    def clean_code(self):
        code = self.cleaned_data["code"].strip()
        if not code:
            raise forms.ValidationError("کد انبار اجباری است.")
        return code


class WarehouseSectionCreateUpdateForm(forms.ModelForm):
    class Meta:
        model = WarehouseSection
        fields = ["name", "code", "description", "is_primary", "is_active"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }