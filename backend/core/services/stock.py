from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction

from core.models import (
    InOutDocument,
    InventorySection,
    InventoryTransaction,
    TransferDocument,
)


# ------------------------------------------------------------------ helpers


def _get_locked_inventory(product, warehouse_section):
    """موجودی بخش را با قفل دیتابیسی برمی‌گرداند؛ اگر نبود می‌سازد."""
    inv, _ = InventorySection.objects.select_for_update().get_or_create(
        product=product,
        warehouse_section=warehouse_section,
        defaults={"quantity": Decimal("0"), "status": "out"},
    )
    return inv


def _apply_delta(inv, delta):
    """delta را اعمال می‌کند، منفی‌شدن را رد می‌کند، و status را همگام می‌کند."""
    new_qty = inv.quantity + delta
    if new_qty < 0:
        raise ValidationError(
            f"موجودی کافی نیست. موجودی فعلی «{inv.product.name}» "
            f"در «{inv.warehouse_section}» برابر {inv.quantity} است."
        )
    inv.quantity = new_qty
    inv.recalc_status()
    inv.save(update_fields=["quantity", "status", "updated"])


# ----------------------------------------------------------- post in / out


@transaction.atomic
def post_in_out_document(document: InOutDocument, user):
    """
    سند Draft را به Posted می‌برد و موجودی را به‌روزرسانی می‌کند.
    در صورت خطا (مثلاً موجودی ناکافی) هیچ تغییری ذخیره نمی‌شود.
    """
    if document.status != "d":
        raise ValidationError("فقط سند پیش‌نویس قابل ثبت است.")

    items = list(document.items.select_related("product"))
    if not items:
        raise ValidationError("سند حداقل باید یک آیتم داشته باشد.")

    sign = 1 if document.document_type == "in" else -1

    for item in items:
        inv = _get_locked_inventory(item.product, document.warehouse_section)
        delta = item.quantity * sign
        _apply_delta(inv, delta)

        InventoryTransaction.objects.create(
            transaction_type=document.document_type,
            quantity=delta,
            status="p",
            product=item.product,
            warehouse_section=document.warehouse_section,
            created_by=user,
            in_out_document=document,
        )

    document.status = "p"
    document.save(update_fields=["status", "updated"])
    return document


# -------------------------------------------------------- cancel in / out


@transaction.atomic
def cancel_in_out_document(document: InOutDocument, user):
    """
    - Draft → Cancelled: موجودی تغییر نمی‌کند.
    - Posted → Cancelled: تراکنش معکوس ساخته می‌شود، تراکنش‌های قبلی حذف نمی‌شوند.
    """
    if document.status == "c":
        raise ValidationError("سند قبلاً لغو شده است.")

    if document.status == "d":
        document.status = "c"
        document.save(update_fields=["status", "updated"])
        return document

    # document.status == "p"
    for tx in document.transactions.select_related("product"):
        inv = _get_locked_inventory(tx.product, tx.warehouse_section)
        _apply_delta(inv, -tx.quantity)

        InventoryTransaction.objects.create(
            transaction_type="reverse",
            quantity=-tx.quantity,
            status="p",
            product=tx.product,
            warehouse_section=tx.warehouse_section,
            created_by=user,
            in_out_document=document,
        )

    document.status = "c"
    document.save(update_fields=["status", "updated"])
    return document


# ادامه‌ی همان فایل




@transaction.atomic
def post_transfer_document(document: TransferDocument, user):
    """
    سند انتقال Draft را Posted می‌کند.
    - مبدا کاهش، مقصد افزایش، در یک عملیات اتمیک.
    - اگر موجودی مبدا کافی نباشد، هیچ تغییری ذخیره نمی‌شود.
    - برای هر آیتم دو تراکنش ساخته می‌شود: transfer_out و transfer_in.
    """
    if document.status != "d":
        raise ValidationError("فقط سند پیش‌نویس قابل ثبت است.")

    if document.from_section_id == document.to_section_id:
        raise ValidationError("بخش مبدا و مقصد نباید یکی باشند.")

    items = list(document.items.select_related("product"))
    if not items:
        raise ValidationError("سند حداقل باید یک آیتم داشته باشد.")

    # آیتم‌های هم‌محصول را ادغام کن تا قفل‌ها کمتر شوند
    totals = {}
    for item in items:
        totals[item.product_id] = totals.get(item.product_id, Decimal("0")) + item.quantity

    for product_id, qty in totals.items():
        product = items[0].product.__class__.objects.get(pk=product_id)  # یا از prefetch

        src = _get_locked_inventory(product, document.from_section)
        dst = _get_locked_inventory(product, document.to_section)

        _apply_delta(src, -qty)   # اگر موجودی کافی نباشد اینجا رد می‌شود
        _apply_delta(dst, +qty)

        InventoryTransaction.objects.bulk_create([
            InventoryTransaction(
                transaction_type="transfer_out",
                quantity=-qty,
                status="p",
                product=product,
                warehouse_section=document.from_section,
                created_by=user,
                transfer_document=document,
            ),
            InventoryTransaction(
                transaction_type="transfer_in",
                quantity=+qty,
                status="p",
                product=product,
                warehouse_section=document.to_section,
                created_by=user,
                transfer_document=document,
            ),
        ])

    document.status = "p"
    document.save(update_fields=["status", "updated"])
    return document


@transaction.atomic
def cancel_transfer_document(document: TransferDocument, user):
    """
    - Draft → Cancelled: موجودی تغییر نمی‌کند.
    - Posted → Cancelled: تراکنش معکوس ساخته می‌شود (reverse).
    """
    if document.status == "c":
        raise ValidationError("سند قبلاً لغو شده است.")

    if document.status == "d":
        document.status = "c"
        document.save(update_fields=["status", "updated"])
        return document

    # document.status == "p"
    for tx in document.transactions.select_related("product"):
        inv = _get_locked_inventory(tx.product, tx.warehouse_section)
        _apply_delta(inv, -tx.quantity)

        InventoryTransaction.objects.create(
            transaction_type="reverse",
            quantity=-tx.quantity,
            status="p",
            product=tx.product,
            warehouse_section=tx.warehouse_section,
            created_by=user,
            transfer_document=document,
        )

    document.status = "c"
    document.save(update_fields=["status", "updated"])
    return document