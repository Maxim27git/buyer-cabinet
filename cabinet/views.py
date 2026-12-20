from pathlib import Path

from django.http import FileResponse
from django.shortcuts import render

from . import mock_data as data
from . import statuses as st

INVOICE_PATH = Path(__file__).resolve().parent / "assets" / "invoice-demo.pdf"

NBSP = "\u00a0"  # неразрывный пробел


def rub(kop: int) -> str:
    """13178600 коп. → «131 786 ₽». Пробелы неразрывные, чтобы сумма не рвалась."""
    rubles, kopecks = divmod(kop, 100)
    whole = f"{rubles:,}".replace(",", NBSP)
    return f"{whole}{NBSP}₽" if kopecks == 0 else f"{whole},{kopecks:02d}{NBSP}₽"


def order_page(request):
    state = request.GET.get("state", st.DEFAULT_STATE)
    if state not in st.DEMO_STATES:
        state = st.DEFAULT_STATE
    processing, payment = st.DEMO_STATES[state]
    st.validate(processing, payment)

    items = []
    for item in data.ITEMS:
        total = data.line_total_kop(item)
        items.append({
            **item,
            "matched": total is not None,
            "price": rub(item["unit_price_kop"]) if total is not None else None,
            "total": rub(total) if total is not None else None,
        })

    pending_count = sum(1 for i in items if not i["matched"])
    matched_count = len(items) - pending_count
    payment_label = dict(st.PAYMENT_STEPS)[payment]

    context = {
        "order": data.ORDER,
        "buyer": data.BUYER,
        "payer": data.PAYER,
        "invoice": data.INVOICE,
        "items": items,
        "matched_count": matched_count,
        "pending_count": pending_count,
        "total": rub(data.priced_total_kop()),
        "state": state,
        "demo_states": [(k, st.DEMO_LABELS[k]) for k in st.DEMO_STATES],
        "processing": processing,
        "payment": payment,
        "payment_label": payment_label,
        "processing_label": dict((k, l) for k, l, _ in st.PROCESSING_STEPS)[processing],
        "processing_steps": st.build_steps(st.PROCESSING_STEPS, processing),
        "payment_steps": st.build_steps(st.PAYMENT_STEPS, payment),
        "guide": st.guidance(processing, payment, pending_count),
        "shipped": processing == "shipped",
    }
    return render(request, "cabinet/order.html", context)


def invoice_pdf(request):
    """Учебный PDF из materials/ отдаётся как есть, вложением."""
    return FileResponse(
        INVOICE_PATH.open("rb"),
        as_attachment=True,
        filename=data.INVOICE["filename"],
        content_type="application/pdf",
    )
