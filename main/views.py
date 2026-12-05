from decimal import Decimal
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction
from django.db.models import F
from .models import TradingCard, CartItem, Order, OrderItem

from .services import get_inventory
from .models import TradingCard, CartItem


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


def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()

    return render(request, 'registration/signup.html', {
        'form': form
    })

@login_required
@require_POST
def add_to_cart(request, card_id):
    card = get_object_or_404(TradingCard, id=card_id)

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        messages.error(request, "Invalid quantity.")
        return redirect("inventory")

    if quantity < 1:
        messages.error(request, "Quantity must be at least 1.")
        return redirect("inventory")

    cart_item, created = CartItem.objects.get_or_create(
        user=request.user,
        card=card,
        defaults={"quantity": quantity}
    )

    new_quantity = quantity if created else cart_item.quantity + quantity

    if new_quantity > card.quantity:
        if created:
            cart_item.delete()

        messages.error(
            request,
            f"Only {card.quantity} copies of {card.name} are available."
        )
        return redirect("inventory")

    cart_item.quantity = new_quantity
    cart_item.save()

    messages.success(request, f"{card.name} added to your cart!")

    return redirect("inventory")


@login_required
def cart(request):
    cart_items = CartItem.objects.filter(
        user=request.user
    ).select_related("card")

    total = sum(
        (item.card.price * item.quantity for item in cart_items),
        Decimal("0.00")
    )

    return render(request, "main/cart.html", {
        "cart_items": cart_items,
        "total": total
    })


@login_required
@require_POST
def update_cart_item(request, item_id):
    cart_item = get_object_or_404(
        CartItem,
        id=item_id,
        user=request.user
    )

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        messages.error(request, "Invalid quantity.")
        return redirect("cart")

    if quantity < 1:
        messages.error(request, "Quantity must be at least 1.")
        return redirect("cart")

    if quantity > cart_item.card.quantity:
        messages.error(
            request,
            f"Only {cart_item.card.quantity} copies are available."
        )
        return redirect("cart")

    cart_item.quantity = quantity
    cart_item.save()

    messages.success(request, "Cart quantity updated.")
    return redirect("cart")


@login_required
@require_POST
def remove_cart_item(request, item_id):
    cart_item = get_object_or_404(
        CartItem,
        id=item_id,
        user=request.user
    )

    card_name = cart_item.card.name
    cart_item.delete()

    messages.success(request, f"{card_name} removed from your cart.")
    return redirect("cart")

@login_required
@require_POST
def checkout(request):

    cart_items = CartItem.objects.filter(
        user=request.user
    ).select_related("card")

    if not cart_items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect("cart")

    try:
        with transaction.atomic():

            total = Decimal("0.00")

            # Create the order
            order = Order.objects.create(
                user=request.user,
                total_price=0
            )

            for item in cart_items:

                card = TradingCard.objects.select_for_update().get(
                    id=item.card.id
                )

                # Check stock again during checkout
                if item.quantity > card.quantity:
                    raise ValueError(
                        f"Not enough stock for {card.name}."
                    )

                # Save the purchased card
                OrderItem.objects.create(
                    order=order,
                    card=card,
                    quantity=item.quantity,
                    price_at_purchase=card.price
                )

                # Calculate total
                total += card.price * item.quantity

                # Deduct inventory
                card.quantity = F("quantity") - item.quantity
                card.save(update_fields=["quantity"])

            # Update final order total
            order.total_price = total
            order.save(update_fields=["total_price"])

            # Empty shopping cart
            cart_items.delete()

    except TradingCard.DoesNotExist:
        messages.error(request, "A card in your cart no longer exists.")
        return redirect("cart")

    except ValueError as error:
        messages.error(request, str(error))
        return redirect("cart")

    messages.success(
        request,
        f"Order {order.order_number} placed successfully!"
    )

    return redirect("order_confirmation", order_id=order.id)

@login_required
def order_confirmation(request, order_id):
    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(request, "main/order_confirmation.html", {
        "order": order
    })

@login_required
def order_history(request):
    orders = Order.objects.filter(
        user=request.user
    ).order_by("-order_date")

    return render(request, "main/order_history.html", {
        "orders": orders
    })