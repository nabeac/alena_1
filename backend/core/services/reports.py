from datetime import timedelta

from django.db.models import Q, Sum
from django.utils import timezone

from core.models import (
    Category,
    InventorySection,
    InventoryTransaction,
    InOutDocument,
    Product,
    TransferDocument,
    Warehouse,
)


# ------------------------------------------------------------ inventory list


def filter_inventory_sections(*, warehouse=None, category=None, status=None, q=None):
    """
    برای صفحه موجودی (بخش ۲۰ و ۲۱ پروپوزال).
    فیلترها: انبار، دسته‌بندی، وضعیت، جستجو.
    """
    qs = (
        InventorySection.objects
        .select_related(
            "product",
            "product__category",
            "product__unit",
            "warehouse_section",
            "warehouse_section__warehouse",
        )
        .filter(is_active=True)
    )

    if warehouse:
        qs = qs.filter(warehouse_section__warehouse=warehouse)
    if category:
        qs = qs.filter(product__category=category)
    if status:
        qs = qs.filter(status=status)
    if q:
        qs = qs.filter(
            Q(product__name__icontains=q)
            | Q(product__code__icontains=q)
            | Q(product__barcode__icontains=q)
        )

    return qs.order_by(
        "warehouse_section__warehouse__name",
        "warehouse_section__name",
        "product__name",
    )


def get_product_section_breakdown(product):
    """موجودی یک محصول در همه‌ی بخش‌ها (برای صفحه‌ی جزئیات محصول)."""
    return (
        InventorySection.objects
        .select_related("warehouse_section", "warehouse_section__warehouse")
        .filter(product=product, is_active=True)
        .order_by(
            "warehouse_section__warehouse__name",
            "warehouse_section__name",
        )
    )


def get_product_total_stock(product):
    """جمع موجودی یک محصول در همه‌ی بخش‌ها."""
    total = (
        InventorySection.objects
        .filter(product=product, is_active=True)
        .aggregate(total=Sum("quantity"))["total"]
    )
    return total or 0


# --------------------------------------------------------------- dashboard


def get_dashboard_stats(recent_transactions_limit=10):
    """
    آمار داشبورد (بخش ۱۹ پروپوزال).
    توجه: «ارزش کل» حذف شده چون قیمت در MVP نیست.
    """
    low_qs = InventorySection.objects.filter(status="low", is_active=True)
    out_qs = InventorySection.objects.filter(status="out", is_active=True)

    recent = (
        InventoryTransaction.objects
        .select_related("product", "warehouse_section", "created_by")
        .order_by("-created")[:recent_transactions_limit]
    )

    return {
        "products_count": Product.objects.filter(is_active=True).count(),
        "warehouses_count": Warehouse.objects.filter(is_active=True).count(),
        "low_stock_count": low_qs.count(),
        "low_stock_products_count": low_qs.values("product_id").distinct().count(),
        "out_of_stock_count": out_qs.count(),
        "out_of_stock_products_count": out_qs.values("product_id").distinct().count(),
        "recent_transactions": recent,
    }


# ------------------------------------------------------------- transactions


def get_transactions_report(
    *,
    warehouse=None,
    section=None,
    product=None,
    category=None,
    transaction_type=None,
    from_date=None,
    to_date=None,
):
    """
    لیست تراکنش‌ها با فیلترهای مختلف.
    ستون‌ها: محصول، تاریخ، نوع تراکنش، مقدار، بخش/انبار، کاربر.
    """
    qs = (
        InventoryTransaction.objects
        .select_related(
            "product",
            "product__category",
            "warehouse_section",
            "warehouse_section__warehouse",
            "created_by",
        )
        .order_by("-created")
    )

    if warehouse:
        qs = qs.filter(warehouse_section__warehouse=warehouse)
    if section:
        qs = qs.filter(warehouse_section=section)
    if product:
        qs = qs.filter(product=product)
    if category:
        qs = qs.filter(product__category=category)
    if transaction_type:
        qs = qs.filter(transaction_type=transaction_type)
    if from_date:
        qs = qs.filter(created__date__gte=from_date)
    if to_date:
        qs = qs.filter(created__date__lte=to_date)

    return qs


def get_product_movement(product, *, from_date=None, to_date=None):
    """گردش یک محصول خاص (بخش ۲۳ پروپوزال)."""
    return get_transactions_report(
        product=product, from_date=from_date, to_date=to_date
    )


# ---------------------------------------------------------------- documents


def get_inout_report(
    *, document_type=None, warehouse=None, section=None,
    status=None, from_date=None, to_date=None,
):
    """گزارش اسناد ورود/خروج."""
    qs = (
        InOutDocument.objects
        .select_related("warehouse_section", "warehouse_section__warehouse")
        .prefetch_related("items__product")
        .order_by("-created")
    )

    if document_type:
        qs = qs.filter(document_type=document_type)
    if warehouse:
        qs = qs.filter(warehouse_section__warehouse=warehouse)
    if section:
        qs = qs.filter(warehouse_section=section)
    if status:
        qs = qs.filter(status=status)
    if from_date:
        qs = qs.filter(created__date__gte=from_date)
    if to_date:
        qs = qs.filter(created__date__lte=to_date)

    return qs


def get_transfer_report(
    *, from_section=None, to_section=None, status=None,
    from_date=None, to_date=None,
):
    """
    گزارش انتقال‌ها.
    سطح سند است تا مبدا و مقصد در یک ردیف دیده شوند
    (چیزی که در سطح تراکنش ممکن نیست).
    """
    qs = (
        TransferDocument.objects
        .select_related(
            "from_section", "from_section__warehouse",
            "to_section", "to_section__warehouse",
        )
        .prefetch_related("items__product")
        .order_by("-created")
    )

    if from_section:
        qs = qs.filter(from_section=from_section)
    if to_section:
        qs = qs.filter(to_section=to_section)
    if status:
        qs = qs.filter(status=status)
    if from_date:
        qs = qs.filter(created__date__gte=from_date)
    if to_date:
        qs = qs.filter(created__date__lte=to_date)

    return qs


# ------------------------------------------------------------------- lookup


def get_lookup_choices():
    """داده‌های لازم برای پر کردن فیلترها و فرم‌ها در یک جا."""
    return {
        "warehouses": Warehouse.objects.filter(is_active=True).order_by("name"),
        "categories": Category.objects.filter(is_active=True).order_by("title"),
    }