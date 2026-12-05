
from django.shortcuts import render, get_object_or_404

from .services import get_inventory
from .models import TradingCard


def home(request):
    return render(request, 'main/home.html', {
        'name': 'User'
    })


def inventory(request):
    game = request.GET.get("game")

    cards = get_inventory(game=game)

    return render(request, 'main/inventory.html', {
        'cards': cards,
        'selected_game': game
    })


def card_detail(request, card_id):
    card = get_object_or_404(TradingCard, id=card_id)

    return render(request, 'main/card_detail.html', {
        'card': card
    })
