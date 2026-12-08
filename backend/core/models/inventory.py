from django.db import models
from django.core.exceptions import ValidationError

from django.conf import settings
from .product import Product
from .warehouse import WarehouseSection
from .stock_document import InOutDocument, TransferDocument
from .constants import (
    SECTION_STATUS,
    TRANSACTION_STATUS,
    TRANSACTION_TYPE_CHOICES,
)


class InventorySection(models.Model):
    quantity = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    status = models.CharField(max_length=3, choices=SECTION_STATUS, default="out")
    is_active = models.BooleanField(default=True)
    updated = models.DateTimeField(auto_now=True)
    created = models.DateTimeField(auto_now_add=True)

    product = models.ForeignKey(
        Product, related_name="inventory_sections", on_delete=models.PROTECT
    )
    warehouse_section = models.ForeignKey(
        WarehouseSection, related_name="inventory_sections", on_delete=models.PROTECT
    )

    class Meta:
        unique_together = ("product", "warehouse_section")
        verbose_name = "موجودی بخش"
        verbose_name_plural = "موجودی بخش‌ها"
        ordering = ["product", "warehouse_section"]

    @property
    def from_warehouse(self):
        return self.warehouse_section.warehouse

    def recalc_status(self):
        if self.quantity <= 0:
            self.status = "out"
        elif self.quantity <= self.product.min_stock:
            self.status = "low"
        else:
            self.status = "in"

    def __str__(self):
        return f"{self.product} @ {self.warehouse_section} = {self.quantity}"


class InventoryTransaction(models.Model):
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPE_CHOICES)
    quantity = models.DecimalField(max_digits=12, decimal_places=3)
    status = models.CharField(max_length=1, choices=TRANSACTION_STATUS, default="p")
    updated = models.DateTimeField(auto_now=True)
    created = models.DateTimeField(auto_now_add=True)

    product = models.ForeignKey(
        Product, on_delete=models.PROTECT, related_name="transactions"
    )
    warehouse_section = models.ForeignKey(
        WarehouseSection, on_delete=models.PROTECT, related_name="transactions"
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="inventory_transactions",
    )

    in_out_document = models.ForeignKey(
        InOutDocument, null=True, blank=True,
        on_delete=models.PROTECT, related_name="transactions",
    )
    transfer_document = models.ForeignKey(
        TransferDocument, null=True, blank=True,
        on_delete=models.PROTECT, related_name="transactions",
    )

    class Meta:
        ordering = ["-created"]
        verbose_name = "تراکنش انبار"
        verbose_name_plural = "تراکنش‌های انبار"

    def clean(self):
        super().clean()
        if bool(self.in_out_document_id) == bool(self.transfer_document_id):
            raise ValidationError("تراکنش باید دقیقاً به یکی از دو نوع سند وصل باشد.")

    def __str__(self):
        return f"{self.get_transaction_type_display()} {self.quantity} × {self.product}"