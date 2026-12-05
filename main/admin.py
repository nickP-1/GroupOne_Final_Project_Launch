from django import forms
from django.contrib import admin

from .models import TradingCard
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

    def save_model(self, request, obj, form, change):
        if not change:
            saved_card = add_or_update_card(obj)

            if saved_card is not obj:
                obj.pk = saved_card.pk
                obj.quantity = saved_card.quantity
        else:
            super().save_model(request, obj, form, change)