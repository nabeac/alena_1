import uuid

from django.core.exceptions import ValidationError
from django.db import models


class Unit(models.Model):
    name = models.CharField(
        max_length=60, unique=True,
        error_messages={"unique": "A unit with this title already exists."},
    )
    symbol = models.CharField(max_length=20, unique=True)
    description = models.TextField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "واحد"
        verbose_name_plural = "واحدها"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Category(models.Model):
    title = models.CharField(
        max_length=60, unique=True,
        error_messages={"unique": "A category with this title already exists."},
    )
    description = models.TextField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created = models.DateTimeField(auto_now_add=True)
    sub_cat = models.ForeignKey(
        "self", related_name="children",
        on_delete=models.PROTECT, null=True, blank=True,
    )

    class Meta:
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"
        ordering = ["title"]

    def __str__(self):
        return self.title

    def clean(self):
        super().clean()
        if self.sub_cat_id and self.pk and self.sub_cat_id == self.pk:
            raise ValidationError("دسته نمی‌تواند زیرمجموعه‌ی خودش باشد.")
        parent = self.sub_cat
        seen = {self.pk} if self.pk else set()
        while parent is not None:
            if parent.pk in seen:
                raise ValidationError("ساختار دسته‌بندی حلقه‌ای است.")
            seen.add(parent.pk)
            parent = parent.sub_cat


class Product(models.Model):
    code = models.CharField(max_length=20, unique=True, blank=True)
    name = models.CharField(max_length=60)
    description = models.TextField(null=True, blank=True)
    barcode = models.CharField(max_length=64, null=True, blank=True, unique=True)
    min_stock = models.PositiveIntegerField()
    updated = models.DateTimeField(auto_now=True)
    created = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    thumbnail = models.ImageField(
        upload_to="product/images/", blank=True, null=True,
    )
    attributes = models.JSONField(default=dict, blank=True)

    unit = models.ForeignKey(Unit, related_name="products", on_delete=models.PROTECT)
    category = models.ForeignKey(Category, related_name="products", on_delete=models.PROTECT)

    class Meta:
        verbose_name = "محصول"
        verbose_name_plural = "محصولات"
        ordering = ["-created"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = f"TMP-{uuid.uuid4().hex[:12]}"
            super().save(*args, **kwargs)
            self.code = f"P-{self.pk:06d}"
            super().save(update_fields=["code"])
            return
        super().save(*args, **kwargs)