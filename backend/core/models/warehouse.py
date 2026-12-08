from django.db import models
from django.core.exceptions import ValidationError


class Warehouse(models.Model):
    name = models.CharField(max_length=60)
    description = models.TextField(blank=True)
    code = models.CharField(max_length=60, unique=True)
    width = models.IntegerField(null=True, blank=True)
    height = models.IntegerField(null=True, blank=True)
    is_primary = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    updated = models.DateTimeField(auto_now=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "انبار"
        verbose_name_plural = "انبارها"

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self.is_primary:
            qs = Warehouse.objects.filter(is_primary=True, is_active=True)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError("قبلاً یک انبار اصلی فعال تعریف شده است.")


class WarehouseSection(models.Model):
    name = models.CharField(max_length=60)
    description = models.TextField(blank=True)
    code = models.CharField(max_length=60)
    width = models.IntegerField(null=True, blank=True)
    height = models.IntegerField(null=True, blank=True)
    is_primary = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    updated = models.DateTimeField(auto_now=True)
    created = models.DateTimeField(auto_now_add=True)

    warehouse = models.ForeignKey(
        Warehouse, related_name="sections", on_delete=models.PROTECT
    )

    class Meta:
        unique_together = ("warehouse", "code")
        verbose_name = "بخش انبار"
        verbose_name_plural = "بخش‌های انبار"

    def __str__(self):
        return f"{self.warehouse.name} / {self.name}"

    def clean(self):
        super().clean()
        if self.is_primary and self.warehouse_id:
            qs = WarehouseSection.objects.filter(
                warehouse_id=self.warehouse_id, is_primary=True, is_active=True
            )
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError("این انبار قبلاً یک بخش اصلی فعال دارد.")