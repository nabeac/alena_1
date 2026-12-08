from django import forms
from django.forms import inlineformset_factory

from core.models import (
    DocumentItem,
    InOutDocument,
    TransferDocument,
)


class InOutDocumentForm(forms.ModelForm):
    class Meta:
        model = InOutDocument
        fields = ["document_type", "warehouse_section", "description"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }


class TransferDocumentForm(forms.ModelForm):
    class Meta:
        model = TransferDocument
        fields = ["from_section", "to_section", "description"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }

    def clean(self):
        cleaned = super().clean()
        src = cleaned.get("from_section")
        dst = cleaned.get("to_section")
        if src and dst and src.id == dst.id:
            raise forms.ValidationError("بخش مبدا و مقصد نباید یکی باشند.")
        return cleaned


class DocumentItemForm(forms.ModelForm):
    class Meta:
        model = DocumentItem
        fields = ["product", "quantity"]
        widgets = {
            "quantity": forms.NumberInput(attrs={"step": "0.001", "min": "0.001"}),
        }

    def clean_quantity(self):
        qty = self.cleaned_data.get("quantity")
        if qty is not None and qty <= 0:
            raise forms.ValidationError("تعداد باید بزرگ‌تر از صفر باشد.")
        return qty


InOutDocumentItemFormSet = inlineformset_factory(
    InOutDocument,
    DocumentItem,
    fk_name="inout_document",
    form=DocumentItemForm,
    extra=1,
    can_delete=True,
    min_num=1,
    validate_min=True,
)

TransferDocumentItemFormSet = inlineformset_factory(
    TransferDocument,
    DocumentItem,
    fk_name="transfer_document",
    form=DocumentItemForm,
    extra=1,
    can_delete=True,
    min_num=1,
    validate_min=True,
)