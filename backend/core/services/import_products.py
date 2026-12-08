from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation

from django.db import transaction
from openpyxl import load_workbook

from core.models import Category, Product, Unit


# ستون‌های مورد انتظار در فایل اکسل (به همین ترتیب در ردیف اول)
EXPECTED_COLUMNS = [
    "name",          # نام محصول (اجباری)
    "code",          # کد محصول (اختیاری، اگر خالی باشد خودکار)
    "category",      # عنوان دسته‌بندی (اجباری، باید موجود باشد)
    "unit",          # نماد واحد (اجباری، باید موجود باشد)
    "min_stock",     # حداقل موجودی (اجباری، عدد ≥ 0)
    "barcode",       # بارکد (اختیاری)
    "description",   # توضیحات (اختیاری)
]


@dataclass
class RowResult:
    row_number: int
    data: dict
    errors: list = field(default_factory=list)

    @property
    def is_valid(self):
        return not self.errors


@dataclass
class ImportResult:
    rows: list           # list[RowResult]
    total: int
    valid_count: int
    error_count: int


# ------------------------------------------------------------------ parsing


def _load_workbook(file_or_path):
    try:
        return load_workbook(file_or_path, data_only=True, read_only=True)
    except Exception as e:
        raise ValueError(f"فایل اکسل قابل خواندن نیست: {e}")


def _get_header_row(worksheet):
    first = next(worksheet.iter_rows(min_row=1, max_row=1, values_only=True), None)
    if not first:
        raise ValueError("فایل اکسل خالی است.")
    return [str(c).strip().lower() if c is not None else "" for c in first]


def _build_column_map(header):
    """نام ستون‌ها را به اندیسشان در ردیف نگاشت می‌کند."""
    return {name: idx for idx, name in enumerate(header) if name}


# --------------------------------------------------------------- validation


def _parse_row(row, col_map, seen_codes, seen_barcodes):
    """یک ردیف را می‌خواند و خطاهایش را برمی‌گرداند."""
    data = {col: None for col in EXPECTED_COLUMNS}
    for name, idx in col_map.items():
        if idx < len(row):
            value = row[idx]
            data[name] = value.strip() if isinstance(value, str) else value

    errors = []

    # --- name
    name = data.get("name")
    if not name:
        errors.append("نام محصول اجباری است.")

    # --- code
    code = data.get("code")
    if code:
        code = str(code).strip()
        if code in seen_codes:
            errors.append(f"کد محصول «{code}» در همین فایل تکراری است.")
        elif Product.objects.filter(code=code).exists():
            errors.append(f"محصولی با کد «{code}» قبلاً ثبت شده است.")
        seen_codes.add(code)
    data["code"] = code or ""

    # --- category
    category_title = data.get("category")
    if not category_title:
        errors.append("دسته‌بندی اجباری است.")
        data["category_obj"] = None
    else:
        category_obj = Category.objects.filter(title=str(category_title).strip()).first()
        if not category_obj:
            errors.append(f"دسته‌بندی «{category_title}» وجود ندارد.")
        data["category_obj"] = category_obj

    # --- unit
    unit_symbol = data.get("unit")
    if not unit_symbol:
        errors.append("واحد اجباری است.")
        data["unit_obj"] = None
    else:
        unit_obj = Unit.objects.filter(symbol=str(unit_symbol).strip()).first()
        if not unit_obj:
            errors.append(f"واحد با نماد «{unit_symbol}» وجود ندارد.")
        data["unit_obj"] = unit_obj

    # --- min_stock
    min_stock = data.get("min_stock")
    if min_stock in (None, ""):
        errors.append("حداقل موجودی اجباری است.")
        data["min_stock"] = None
    else:
        try:
            ms = int(Decimal(str(min_stock)))
            if ms < 0:
                raise ValueError
            data["min_stock"] = ms
        except (InvalidOperation, ValueError):
            errors.append("حداقل موجودی باید عدد صحیح نامنفی باشد.")
            data["min_stock"] = None

    # --- barcode
    barcode = data.get("barcode")
    if barcode:
        barcode = str(barcode).strip()
        if barcode in seen_barcodes:
            errors.append(f"بارکد «{barcode}» در همین فایل تکراری است.")
        elif Product.objects.filter(barcode=barcode).exists():
            errors.append(f"محصولی با بارکد «{barcode}» قبلاً ثبت شده است.")
        seen_barcodes.add(barcode)
    data["barcode"] = barcode or None

    # --- description
    description = data.get("description")
    data["description"] = str(description).strip() if description else ""

    return data, errors


# ------------------------------------------------------------------- public


def preview_import(file_or_path):
    """
    فایل را می‌خواند و بدون ذخیره‌ی چیزی، هر ردیف را اعتبارسنجی می‌کند.
    خروجی: ImportResult
    """
    wb = _load_workbook(file_or_path)
    ws = wb.active
    if ws is None:
        raise ValueError("فایل اکسل هیچ شیت فعالی ندارد.")

    header = _get_header_row(ws)
    col_map = _build_column_map(header)

    # چک ستون‌های اجباری
    missing = [c for c in ("name", "category", "unit", "min_stock") if c not in col_map]
    if missing:
        raise ValueError(
            "ستون‌های اجباری در فایل پیدا نشد: " + ", ".join(missing)
        )

    rows = []
    seen_codes = set()
    seen_barcodes = set()

    for idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        # ردیف کاملاً خالی را نادیده بگیر
        if row is None or all(v in (None, "") for v in row):
            continue

        data, errors = _parse_row(row, col_map, seen_codes, seen_barcodes)
        rows.append(RowResult(row_number=idx, data=data, errors=errors))

    valid_count = sum(1 for r in rows if r.is_valid)
    return ImportResult(
        rows=rows,
        total=len(rows),
        valid_count=valid_count,
        error_count=len(rows) - valid_count,
    )


@transaction.atomic
def confirm_import(preview_result):
    """
    فقط ردیف‌های معتبر را ذخیره می‌کند.
    اگر همه‌ی ردیف‌ها معتبر باشند، همه ذخیره می‌شوند یا هیچ‌کدام (اتمیک).
    """
    if preview_result.error_count > 0:
        raise ValueError("فایل خطا دارد. ابتدا خطاها را اصلاح کنید.")

    created = []
    for row in preview_result.rows:
        if not row.is_valid:
            continue
        d = row.data
        product = Product.objects.create(
            name=d["name"],
            code=d.get("code") or "",
            barcode=d.get("barcode"),
            description=d.get("description") or "",
            min_stock=d["min_stock"],
            category=d["category_obj"],
            unit=d["unit_obj"],
        )
        created.append(product)

    return created