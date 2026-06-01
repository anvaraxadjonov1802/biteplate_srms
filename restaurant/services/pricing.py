from abc import ABC, abstractmethod
from decimal import Decimal


class PricingStrategy(ABC):
    @abstractmethod
    def calculate(self, order):
        pass


class StandardPricing(PricingStrategy):
    def calculate(self, order):
        subtotal = Decimal(order.total_amount())
        discount = Decimal("0.00")
        tax = subtotal * Decimal("0.12")
        total = subtotal + tax

        return {
            "strategy": "Standard Pricing",
            "subtotal": subtotal,
            "discount": discount,
            "tax": tax,
            "total": total
        }


class HappyHourPricing(PricingStrategy):
    def calculate(self, order):
        subtotal = Decimal(order.total_amount())
        discount = subtotal * Decimal("0.20")
        taxable_amount = subtotal - discount
        tax = taxable_amount * Decimal("0.12")
        total = taxable_amount + tax

        return {
            "strategy": "Happy Hour Pricing",
            "subtotal": subtotal,
            "discount": discount,
            "tax": tax,
            "total": total
        }


class LoyaltyCardPricing(PricingStrategy):
    def calculate(self, order):
        subtotal = Decimal(order.total_amount())
        discount = subtotal * Decimal("0.10")
        taxable_amount = subtotal - discount
        tax = taxable_amount * Decimal("0.12")
        total = taxable_amount + tax

        return {
            "strategy": "Loyalty Card Pricing",
            "subtotal": subtotal,
            "discount": discount,
            "tax": tax,
            "total": total
        }


class PricingContext:
    def __init__(self, strategy: PricingStrategy):
        self.strategy = strategy

    def set_strategy(self, strategy: PricingStrategy):
        self.strategy = strategy

    def calculate_total(self, order):
        return self.strategy.calculate(order)


def get_pricing_strategy(strategy_name: str):
    strategies = {
        "standard": StandardPricing(),
        "happy_hour": HappyHourPricing(),
        "loyalty": LoyaltyCardPricing(),
    }

    return strategies.get(strategy_name, StandardPricing())