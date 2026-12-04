
from django.db import models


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
