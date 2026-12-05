from django import forms
from django.contrib import admin

from .models import TradingCard, CartItem, Order, OrderItem
from .services import add_or_update_card


class TradingCardAdminForm(forms.ModelForm):

    class Meta:
        model = TradingCard
        fields = "__all__"

    def validate_constraints(self):
        if self.instance.pk is None:
            required_fields = [
                "game",
                "name",
                "set_name",
                "card_number",
                "condition"
            ]

            if all(
                field in self.cleaned_data
                and self.cleaned_data[field] is not None
                for field in required_fields
            ):
                duplicate_exists = TradingCard.objects.filter(
                    game=self.cleaned_data["game"],
                    name=self.cleaned_data["name"],
                    set_name=self.cleaned_data["set_name"],
                    card_number=self.cleaned_data["card_number"],
                    condition=self.cleaned_data["condition"]
                ).exists()

                if duplicate_exists:
                    return

        super().validate_constraints()


@admin.register(TradingCard)
class TradingCardAdmin(admin.ModelAdmin):
    form = TradingCardAdminForm

    list_display = (
        "name",
        "game",
        "set_name",
        "rarity",
        "condition",
        "price",
        "quantity",
    )

    search_fields = ("name", "set_name", "card_number")
    list_filter = ("game", "rarity", "condition")

    def save_model(self, request, obj, form, change):
        if not change:
            saved_card = add_or_update_card(obj)

            if saved_card is not obj:
                obj.pk = saved_card.pk
                obj.quantity = saved_card.quantity
        else:
            super().save_model(request, obj, form, change)


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ("user", "card", "quantity")
    search_fields = ("user__username", "card__name")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "order_number",
        "user",
        "order_date",
        "total_price",
        "status",
    )

    search_fields = ("order_number", "user__username")
    list_filter = ("status", "order_date")


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = (
        "order",
        "card",
        "quantity",
        "price_at_purchase",
    )

    search_fields = ("order__order_number", "card__name")
