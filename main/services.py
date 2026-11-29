from django.db import transaction

from .models import PokemonCard


@transaction.atomic
def add_or_update_card(card):
    existing_card = PokemonCard.objects.filter(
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