"""Учебные данные заявки — перенесены из materials/order.json.

Почему данные из материалов, а не придуманные: задание требует показать
«реквизиты из учебных данных», а приложенный учебный PDF-счёт содержит
именно эти 9 позиций на 131 786,00 ₽. Так страница и счёт совпадают
до копейки.

Деньги хранятся в копейках (int), чтобы не было ошибок округления float.
"""
from datetime import date

ORDER = {
    "number": "853933",
    # В order.json даты нет — для прототипа задана условная дата поступления.
    "created": date(2026, 12, 18),
    "currency": "RUB",
    "total_count": 10,
}

BUYER = {
    "name": "ООО Учебный покупатель",
    "inn": "0000000000",
    "kpp": "000000000",
    "address": "Учебный адрес, дом 0",
    "email": "buyer@example.com",
    "note": "Вымышленные учебные реквизиты. Не для реальных платежей.",
}

# None — плательщик совпадает с покупателем (как в учебных данных).
# Если задать словарь той же структуры, что BUYER, на странице появится
# вторая колонка «Плательщик».
PAYER = None

INVOICE = {
    "number": "DEMO-853933",
    "filename": "invoice-DEMO-853933.pdf",
    "note": "Учебный счёт. Не для реальных платежей.",
}

# status: "matched" — товар поставщика подобран, "pending" — ожидает подбора.
ITEMS = [
    {
        "id": 1,
        "client_name": "Труба НПВХ для наружной канализации SN4 Ду110, 3 м",
        "supplier_name": "Труба ПВХ Sinikon DN110×3,2 SN4, 3000 мм",
        "supplier_sku": "DEMO-001",
        "quantity": 8,
        "unit": "шт.",
        "unit_price_kop": 203800,
        "shipping_eta": "2–3 рабочих дня после оплаты",
        "status": "matched",
    },
    {
        "id": 2,
        "client_name": "Труба НПВХ SN4 Ду110, 2 м",
        "supplier_name": "Труба ПВХ для наружной канализации DN110 SN4, 2000 мм",
        "supplier_sku": "DEMO-002",
        "quantity": 32,
        "unit": "шт.",
        "unit_price_kop": 90500,
        "shipping_eta": "2–3 рабочих дня после оплаты",
        "status": "matched",
    },
    {
        "id": 3,
        "client_name": "Отвод DN110 45°",
        "supplier_name": "Отвод ПВХ для наружной канализации DN110, 45°",
        "supplier_sku": "DEMO-003",
        "quantity": 12,
        "unit": "шт.",
        "unit_price_kop": 41000,
        "shipping_eta": "2–3 рабочих дня после оплаты",
        "status": "matched",
    },
    {
        "id": 4,
        "client_name": "Отвод DN110 87°",
        "supplier_name": "Отвод ПВХ для наружной канализации DN110, 87°",
        "supplier_sku": "DEMO-004",
        "quantity": 10,
        "unit": "шт.",
        "unit_price_kop": 45500,
        "shipping_eta": "2–3 рабочих дня после оплаты",
        "status": "matched",
    },
    {
        "id": 5,
        "client_name": "Тройник DN110 45°",
        "supplier_name": "Тройник ПВХ для наружной канализации DN110, 45°",
        "supplier_sku": "DEMO-005",
        "quantity": 6,
        "unit": "шт.",
        "unit_price_kop": 98000,
        "shipping_eta": "2–3 рабочих дня после оплаты",
        "status": "matched",
    },
    {
        "id": 6,
        "client_name": "Муфта DN110",
        "supplier_name": "Муфта ПВХ соединительная для наружной канализации DN110",
        "supplier_sku": "DEMO-006",
        "quantity": 14,
        "unit": "шт.",
        "unit_price_kop": 26500,
        "shipping_eta": "2–3 рабочих дня после оплаты",
        "status": "matched",
    },
    {
        "id": 7,
        "client_name": "Заглушка DN110",
        "supplier_name": "Заглушка ПВХ для наружной канализации DN110",
        "supplier_sku": "DEMO-007",
        "quantity": 8,
        "unit": "шт.",
        "unit_price_kop": 19000,
        "shipping_eta": "2–3 рабочих дня после оплаты",
        "status": "matched",
    },
    {
        "id": 8,
        "client_name": "Труба DN160, 3 м",
        "supplier_name": "Труба ПВХ для наружной канализации DN160 SN4, 3000 мм",
        "supplier_sku": "DEMO-008",
        "quantity": 10,
        "unit": "шт.",
        "unit_price_kop": 487000,
        "shipping_eta": "5–7 рабочих дней после оплаты",
        "status": "matched",
    },
    {
        "id": 9,
        "client_name": "Клапан обратный DN110",
        "supplier_name": "Клапан обратный канализационный DN110",
        "supplier_sku": "DEMO-009",
        "quantity": 2,
        "unit": "шт.",
        "unit_price_kop": 862100,
        "shipping_eta": "5–7 рабочих дней после оплаты",
        "status": "matched",
    },
    {
        "id": 10,
        "client_name": "Тройник DN160/110 45°",
        "supplier_name": None,
        "supplier_sku": None,
        "quantity": 4,
        "unit": "шт.",
        "unit_price_kop": None,
        "shipping_eta": None,
        "status": "pending",
    },
]


def line_total_kop(item: dict) -> int | None:
    """Сумма по позиции в копейках; None — цены ещё нет (не 0!)."""
    if item["status"] != "matched" or item["unit_price_kop"] is None:
        return None
    return item["unit_price_kop"] * item["quantity"]


def priced_total_kop(items: list[dict] = ITEMS) -> int:
    """Итог только по оценённым позициям."""
    return sum(t for t in (line_total_kop(i) for i in items) if t is not None)


EXPECTED_TOTAL_KOP = 13_178_600  # 131 786,00 ₽ — из задания и учебного счёта


if __name__ == "__main__":
    total = priced_total_kop()
    matched = sum(1 for i in ITEMS if i["status"] == "matched")
    print(f"Подобрано позиций: {matched} из {len(ITEMS)}")
    print(total / 100)
    assert total == EXPECTED_TOTAL_KOP, f"Сумма не сходится: {total}"
