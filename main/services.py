
from django.db import transaction

from .models import TradingCard


@transaction.atomic
def add_or_update_card(card):
    existing_card = TradingCard.objects.filter(
        game=card.game,
        name=card.name,
        set_name=card.set_name,
        card_number=card.card_number,
        condition=card.condition
    ).first()

    if existing_card:
        existing_card.quantity += card.quantity
        existing_card.save(update_fields=["quantity"])
        return existing_card

    card.save()
    return card

def get_inventory(game=None):
    inventory = TradingCard.objects.all()

    if game:
        inventory = inventory.filter(game=game)

    return inventory.order_by("game", "name")
