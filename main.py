"""
Система оформления заказа кофе в кофейне.
Модель заказа CoffeeOrder.
"""

from typing import Tuple


class CoffeeOrder:
    """Класс, представляющий заказ кофе."""

    # Базовые цены на напитки
    BASE_PRICES: dict[str, float] = {
        "espresso": 200.0,
        "americano": 250.0,
        "latte": 300.0,
        "cappuccino": 320.0,
    }

    # Множители размера
    SIZE_MULTIPLIERS: dict[str, float] = {
        "small": 1.0,
        "medium": 1.2,
        "large": 1.4,
    }

    # Доплаты за молоко
    MILK_PRICES: dict[str, float] = {
        "none": 0.0,
        "whole": 30.0,
        "skim": 30.0,
        "oat": 60.0,
        "soy": 50.0,
    }

    # Стоимость одного сиропа
    SYRUP_PRICE: float = 40.0

    # Доплата за лёд
    ICED_PRICE: float = 0.2

    # Лимиты
    MAX_SUGAR: int = 5
    MAX_SYRUP_COUNT: int = 4

    # Допустимые значения
    VALID_BASES: Tuple[str, ...] = ("espresso", "americano", "latte", "cappuccino")
    VALID_SIZES: Tuple[str, ...] = ("small", "medium", "large")
    VALID_MILK_TYPES: Tuple[str, ...] = ("none", "whole", "skim", "oat", "soy")

    def __init__(
        self,
        base: str,
        size: str,
        milk: str = "none",
        syrups: Tuple[str, ...] = (),
        sugar: int = 0,
        iced: bool = False,
    ) -> None:
        """
        Инициализация заказа кофе.

        Args:
            base: Основа напитка (espresso, americano, latte, cappuccino)
            size: Размер (small, medium, large)
            milk: Тип молока (none, whole, skim, oat, soy)
            syrups: Кортеж с названиями сиропов
            sugar: Количество ложек сахара (0-5)
            iced: Наличие льда

        Raises:
            ValueError: Если переданы недопустимые значения
        """
        # Валидация base
        if not base or base not in self.VALID_BASES:
            raise ValueError(
                f"base must be one of {self.VALID_BASES}, got '{base}'"
            )

        # Валидация size
        if not size or size not in self.VALID_SIZES:
            raise ValueError(
                f"size must be one of {self.VALID_SIZES}, got '{size}'"
            )

        # Валидация milk
        if milk not in self.VALID_MILK_TYPES:
            raise ValueError(
                f"milk must be one of {self.VALID_MILK_TYPES}, got '{milk}'"
            )

        # Валидация syrups (не более 4)
        if len(syrups) > self.MAX_SYRUP_COUNT:
            raise ValueError(
                f"Too many syrups. Maximum is {self.MAX_SYRUP_COUNT}, got {len(syrups)}"
            )

        # Валидация sugar (0-5)
        if not isinstance(sugar, int) or sugar < 0 or sugar > self.MAX_SUGAR:
            raise ValueError(
                f"sugar must be integer between 0 and {self.MAX_SUGAR}, got {sugar}"
            )

        self._base = base
        self._size = size
        self._milk = milk
        self._syrups = tuple(syrups)  # неизменяемая коллекция
        self._sugar = sugar
        self._iced = iced

        # Ленивый подсчёт цены (вычисляем только при запросе)
        self._price: float | None = None

    # ---- Свойства для доступа к полям ----

    @property
    def base(self) -> str:
        """Основа напитка."""
        return self._base

    @property
    def size(self) -> str:
        """Размер напитка."""
        return self._size

    @property
    def milk(self) -> str:
        """Тип молока."""
        return self._milk

    @property
    def syrups(self) -> Tuple[str, ...]:
        """Кортеж с добавленными сиропами."""
        return self._syrups

    @property
    def sugar(self) -> int:
        """Количество ложек сахара."""
        return self._sugar

    @property
    def iced(self) -> bool:
        """Наличие льда."""
        return self._iced

    @property
    def price(self) -> float:
        """
        Рассчитанная цена заказа.

        Returns:
            float: Финальная цена с округлением до 2 знаков
        """
        if self._price is None:
            self._price = self._calculate_price()
        return self._price

    @property
    def description(self) -> str:
        """
        Человекочитаемое описание заказа.

        Returns:
            str: Строка с описанием напитка
        """
        parts = [self._size, self._base]

        # Добавляем молоко (если не 'none')
        if self._milk != "none":
            milk_names = {
                "whole": "whole",
                "skim": "skim",
                "oat": "oat",
                "soy": "soy",
            }
            parts.append(f"with {milk_names[self._milk]} milk")

        # Добавляем сиропы
        if self._syrups:
            syrup_str = "+".join(self._syrups)
            parts.append(f"+{syrup_str}")

        # Добавляем лёд
        if self._iced:
            parts.append("iced")

        # Добавляем сахар
        if self._sugar > 0:
            sugar_word = "tsp sugar" if self._sugar == 1 else "tsp sugar"
            parts.append(f"{self._sugar} {sugar_word}")

        return " ".join(parts)

    def _calculate_price(self) -> float:
        """
        Расчёт цены заказа по формуле.

        Формула: (базовая_цена * множитель_размера) + доплата_за_молоко +
                 (количество_сиропов * цена_сиропа) + доплата_за_лёд

        Returns:
            float: Итоговая цена
        """
        base_price = self.BASE_PRICES[self._base]
        size_multiplier = self.SIZE_MULTIPLIERS[self._size]
        milk_price = self.MILK_PRICES[self._milk]
        syrup_price = len(self._syrups) * self.SYRUP_PRICE
        iced_price = self.ICED_PRICE if self._iced else 0.0

        total = (base_price * size_multiplier) + milk_price + syrup_price + iced_price
        return round(total, 2)

    def __str__(self) -> str:
        """
        Строковое представление заказа.

        Returns:
            str: Описание заказа или цена, если описание пусто
        """
        if self.description:
            return f"{self.description} — {self.price} руб."
        return f"{self.price} руб."


# -------------------------------------------------------------------
# Проверка работы класса
# -------------------------------------------------------------------

def main() -> None:
    """Функция для тестирования CoffeeOrder."""
    print("=" * 50)
    print("Тестирование CoffeeOrder")
    print("=" * 50)

    # 1. Базовый заказ (без доп. опций)
    order1 = CoffeeOrder(base="espresso", size="small")
    print(f"Заказ 1: {order1}")
    print(f"  Описание: {order1.description}")
    print(f"  Цена: {order1.price}")
    print(f"  Типы: base={order1.base}, size={order1.size}")
    print()

    # 2. Заказ с молоком
    order2 = CoffeeOrder(base="latte", size="medium", milk="oat")
    print(f"Заказ 2: {order2}")
    print(f"  Описание: {order2.description}")
    print(f"  Цена: {order2.price}")
    print()

    # 3. Заказ с сиропами и сахаром
    order3 = CoffeeOrder(
        base="cappuccino",
        size="large",
        milk="soy",
        syrups=("vanilla", "caramel"),
        sugar=2,
    )
    print(f"Заказ 3: {order3}")
    print(f"  Описание: {order3.description}")
    print(f"  Цена: {order3.price}")
    print(f"  Сиропы: {order3.syrups}")
    print()

    # 4. Холодный напиток со льдом
    order4 = CoffeeOrder(
        base="americano",
        size="small",
        iced=True,
        sugar=1,
    )
    print(f"Заказ 4: {order4}")
    print(f"  Описание: {order4.description}")
    print(f"  Цена: {order4.price}")
    print()

    # 5. Максимально навороченный заказ
    order5 = CoffeeOrder(
        base="latte",
        size="large",
        milk="oat",
        syrups=("hazelnut", "chocolate", "vanilla"),
        sugar=3,
        iced=True,
    )
    print(f"Заказ 5: {order5}")
    print(f"  Описание: {order5.description}")
    print(f"  Цена: {order5.price}")
    print()

    # 6. Проверка валидации (должны выбросить исключения)
    print("Проверка валидации:")
    try:
        invalid = CoffeeOrder(base="", size="small")  # пустой base
        print("  Test 1 failed")
    except ValueError as e:
        print(f"  Test 1 OK — поймали ошибку: {str(e)[:50]}...")

    try:
        invalid = CoffeeOrder(base="espresso", size="huge")  # неверный size
        print("  Test 2 failed")
    except ValueError as e:
        print(f"  Test 2 OK — поймали ошибку: {str(e)[:50]}...")

    try:
        invalid = CoffeeOrder(
            base="latte", size="small", syrups=("a", "b", "c", "d", "e")  # 5 сиропов
        )
        print("  Test 3 failed")
    except ValueError as e:
        print(f"  Test 3 OK — поймали ошибку: {str(e)[:50]}...")

    try:
        invalid = CoffeeOrder(base="latte", size="small", sugar=10)  # слишком много сахара
        print("  Test 4 failed")
    except ValueError as e:
        print(f"  Test 4 OK — поймали ошибку: {str(e)[:50]}...")

    print()
    print("Все тесты пройдены!")


if __name__ == "__main__":
    main()