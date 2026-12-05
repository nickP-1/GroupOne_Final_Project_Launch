import uuid

from django.conf import settings
from django.db import models


def generate_order_number():
    return uuid.uuid4().hex[:12].upper()


class TradingCard(models.Model):

    GAME_CHOICES = [
        ("pokemon", "Pokémon"),
        ("magic", "Magic: The Gathering"),
    ]

    game = models.CharField(
        max_length=20,
        choices=GAME_CHOICES,
        default="pokemon"
    )

    name = models.CharField(max_length=100)
    rarity = models.CharField(max_length=50)
    set_name = models.CharField(max_length=100)
    card_number = models.CharField(max_length=20)
    condition = models.CharField(max_length=30)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True)
    image_url = models.URLField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "game",
                    "name",
                    "set_name",
                    "card_number",
                    "condition"
                ],
                name="unique_trading_card"
            )
        ]

    def __str__(self):
        return f"{self.name} - {self.set_name} ({self.card_number})"


class CartItem(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="cart_items"
    )

    card = models.ForeignKey(
        TradingCard,
        on_delete=models.CASCADE,
        related_name="cart_items"
    )

    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "card"],
                name="unique_user_cart_card"
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.card.name} x {self.quantity}"


class Order(models.Model):

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    order_number = models.CharField(
        max_length=12,
        unique=True,
        default=generate_order_number,
        editable=False
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders"
    )

    order_date = models.DateTimeField(auto_now_add=True)

    total_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )

    def __str__(self):
        return f"Order {self.order_number} - {self.user}"


class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items"
    )

    card = models.ForeignKey(
        TradingCard,
        on_delete=models.PROTECT,
        related_name="order_items"
    )

    quantity = models.PositiveIntegerField()

    price_at_purchase = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def __str__(self):
        return f"{self.card.name} x {self.quantity}"
