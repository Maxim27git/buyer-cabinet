"""Статусы заявки глазами покупателя.

Почему ДВА независимых трека, а не одна цепочка:
  * обработку заявки ведёт менеджер (подбор, предложение, отгрузка),
    а оплату — бухгалтерия покупателя. Это разные люди и разные события;
  * в одной линейной цепочке нельзя честно показать комбинации вроде
    «предложение готово, но счёт ещё не выставлен» или «оплачено, но
    ещё не отгружено» — пришлось бы плодить гибридные статусы;
  * покупателю важно отдельно видеть «что с товаром» и «что с деньгами».

Названия — с точки зрения покупателя (что он видит), а не внутренние
статусы учётной системы («в работе у МОП», «резерв» и т. п.).
"""
from dataclasses import dataclass

# --- Трек 1: обработка заявки -------------------------------------------
# received    — заявка дошла до компании; покупатель уверен, что её не потеряли.
# matching    — менеджер подбирает товары поставщиков под позиции клиента.
# offer_ready — предложение с ценами готово; покупатель может его проверить.
#               Остаётся «текущим» и после оплаты, пока товар не отгружен:
#               отдельный статус «комплектуется» в прототипе не нужен.
# shipped     — товар передан в доставку; финальный этап.
PROCESSING_STEPS = [
    ("received", "Заявка получена", "Мы получили вашу заявку"),
    ("matching", "Подбор товаров", "Менеджер подбирает товары поставщиков"),
    ("offer_ready", "Предложение готово", "Цены и сроки по позициям"),
    ("shipped", "Отгружено", "Товар передан в доставку"),
]

# --- Трек 2: оплата ------------------------------------------------------
# not_issued — счёта ещё нет: платить нечего (и нельзя).
# invoiced   — счёт выставлен, ждём оплату — это действие покупателя.
# paid       — оплата поступила.
PAYMENT_STEPS = [
    ("not_issued", "Счёт не выставлен"),
    ("invoiced", "Счёт выставлен"),
    ("paid", "Оплачен"),
]

PROCESSING_KEYS = [k for k, *_ in PROCESSING_STEPS]
PAYMENT_KEYS = [k for k, _ in PAYMENT_STEPS]

# Демо-состояния (?state=...). Позиции и сумма не меняются — только статусы.
DEMO_STATES = {
    "received": ("received", "not_issued"),
    "matching": ("matching", "not_issued"),
    "offer": ("offer_ready", "not_issued"),
    "invoiced": ("offer_ready", "invoiced"),
    "paid": ("offer_ready", "paid"),
    "shipped": ("shipped", "paid"),
}
DEMO_LABELS = {
    "received": "Получена",
    "matching": "Подбор",
    "offer": "Предложение",
    "invoiced": "Счёт выставлен",
    "paid": "Оплачено",
    "shipped": "Отгружено",
}
DEFAULT_STATE = "offer"


def validate(processing: str, payment: str) -> None:
    """Допустимые сочетания треков (правила переходов).

    * Счёт выставляется только по готовому предложению: без цен выставлять
      нечего, поэтому invoiced/paid возможны лишь с offer_ready и дальше.
    * Отгрузка — только после оплаты (модель предоплаты, обычная для B2B
      с новым клиентом), поэтому shipped требует paid.
    * Оба трека идут только вперёд; откат (например, отмена счёта)
      в прототипе не моделируется.
    """
    p = PROCESSING_KEYS.index(processing)
    if payment != "not_issued" and p < PROCESSING_KEYS.index("offer_ready"):
        raise ValueError("Счёт возможен только после готового предложения")
    if processing == "shipped" and payment != "paid":
        raise ValueError("Отгрузка возможна только после оплаты")


@dataclass
class Guidance:
    needs_action: bool
    title: str
    text: str
    next_step: str


def guidance(processing: str, payment: str, pending_count: int) -> Guidance:
    """Вычисляет needs_action и текст «что делать покупателю».

    needs_action истинно ровно в двух случаях — когда процесс стоит
    и ждёт именно покупателя:
      1) предложение готово, счёта нет → нужно проверить и подтвердить;
      2) счёт выставлен → нужно оплатить.
    """
    needs_action = (
        processing == "offer_ready" and payment == "not_issued"
    ) or payment == "invoiced"

    pending_hint = (
        f" {pending_count} позиция ещё подбирается — пришлём по ней "
        "дополнительное предложение."
        if pending_count
        else ""
    )

    if processing == "received":
        return Guidance(
            needs_action, "Ничего делать не нужно",
            "Заявка зарегистрирована и передана менеджеру.",
            "Менеджер начнёт подбор товаров — обычно в течение рабочего дня.",
        )
    if processing == "matching":
        return Guidance(
            needs_action, "Ничего делать не нужно",
            "Менеджер подбирает товары поставщиков под позиции вашей заявки. "
            "Наименования могут отличаться от ваших — связь видна в таблице.",
            "Когда подбор завершится, предложение с ценами появится здесь.",
        )
    if processing == "offer_ready" and payment == "not_issued":
        return Guidance(
            needs_action, "Проверьте предложение",
            "Сверьте предложенные товары с позициями вашей заявки и "
            "подтвердите менеджеру — после этого мы выставим счёт."
            + pending_hint,
            "Выставим счёт на подобранные позиции.",
        )
    if payment == "invoiced":
        return Guidance(
            needs_action, "Оплатите счёт",
            "Счёт выставлен на подобранные позиции. Скачайте его и "
            "передайте в бухгалтерию." + pending_hint,
            "После поступления оплаты начнём отгрузку (2–7 рабочих дней).",
        )
    if processing == "offer_ready" and payment == "paid":
        return Guidance(
            needs_action, "Ничего делать не нужно",
            "Оплата получена. Комплектуем заказ к отгрузке.",
            "Отгрузка в сроки, указанные по каждой позиции.",
        )
    # shipped + paid
    return Guidance(
        needs_action, "Заказ отгружен",
        "Товар передан в доставку. Документы приложены к отгрузке."
        + pending_hint,
        "Примите товар и проверьте комплектность.",
    )


def build_steps(steps: list, current: str) -> list[dict]:
    """Готовит этапы для прогресс-индикатора: done / current / upcoming."""
    keys = [s[0] for s in steps]
    cur = keys.index(current)
    last = len(keys) - 1
    result = []
    for i, step in enumerate(steps):
        if i < cur or (i == cur == last):
            state = "done"  # финальный этап считаем завершённым
        elif i == cur:
            state = "current"
        else:
            state = "upcoming"
        result.append({
            "key": step[0],
            "label": step[1],
            "hint": step[2] if len(step) > 2 else "",
            "state": state,
            "num": i + 1,
        })
    return result
