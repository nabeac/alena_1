from django.db import models
from django.core.exceptions import ValidationError

from .warehouse import WarehouseSection
from .product import Product
from .constants import (
    TRANSACTION_STATUS,
    DOCUMENT_TYPE_CHOICES,
)


class DocumentItem(models.Model):
    product = models.ForeignKey(
        Product, on_delete=models.PROTECT, related_name="document_items"
    )
    quantity = models.DecimalField(max_digits=12, decimal_places=3)

    inout_document = models.ForeignKey(
        "InOutDocument", null=True, blank=True,
        on_delete=models.CASCADE, related_name="items",
    )
    transfer_document = models.ForeignKey(
        "TransferDocument", null=True, blank=True,
        on_delete=models.CASCADE, related_name="items",
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(                                          # ← check → condition
                    models.Q(inout_document__isnull=False, transfer_document__isnull=True)
                    | models.Q(inout_document__isnull=True, transfer_document__isnull=False)
                ),
                name="document_item_one_parent_only",
            )
        ]

    def clean(self):
        super().clean()
        if self.pk and bool(self.inout_document_id) == bool(self.transfer_document_id):
            raise ValidationError("آیتم سند باید دقیقاً به یکی از سندها وصل باشد.")

    def __str__(self):
        return f"{self.product} × {self.quantity}"


class InOutDocument(models.Model):
    document_type = models.CharField(max_length=5, choices=DOCUMENT_TYPE_CHOICES)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=1, choices=TRANSACTION_STATUS, default="d")
    updated = models.DateTimeField(auto_now=True)
    created = models.DateTimeField(auto_now_add=True)

    warehouse_section = models.ForeignKey(
        WarehouseSection, related_name="inout_documents", on_delete=models.PROTECT
    )

    @property
    def from_warehouse(self):
        return self.warehouse_section.warehouse

    def __str__(self):
        return f"{self.get_document_type_display()} - #{self.pk}"


class TransferDocument(models.Model):
    description = models.TextField(blank=True)
    status = models.CharField(max_length=1, choices=TRANSACTION_STATUS, default="d")
    updated = models.DateTimeField(auto_now=True)
    created = models.DateTimeField(auto_now_add=True)

    from_section = models.ForeignKey(
        WarehouseSection, related_name="transfers_out", on_delete=models.PROTECT
    )
    to_section = models.ForeignKey(
        WarehouseSection, related_name="transfers_in", on_delete=models.PROTECT
    )

    @property
    def from_warehouse(self):
        return self.from_section.warehouse

    @property
    def to_warehouse(self):
        return self.to_section.warehouse

    def clean(self):
        super().clean()
        if self.from_section_id and self.from_section_id == self.to_section_id:
            raise ValidationError("بخش مبدا و مقصد نباید یکی باشند.")

    def __str__(self):
        return f"انتقال #{self.pk}: {self.from_section} → {self.to_section}"