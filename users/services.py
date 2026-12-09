import stripe
from config.settings import STRIPE_API_KEY
from forex_python.converter import CurrencyRates

stripe.api_key = STRIPE_API_KEY


def create_stripe_product(product_name, product_description):
    """Создает продукт в страйпе"""
    stripe_product = stripe.Product.create(
        name=product_name,
        description=product_description
    )
    return stripe_product


def convert_rub_to_usd(payment_amount):
    """Конвертирует рубли в доллары"""
    c = CurrencyRates()
    rate = c.get_rate('RUB', 'USD')
    return int(payment_amount * rate)


def create_stripe_price(payment_amount):
    """Создает цену в страйпе."""
    return stripe.Price.create(
        currency="usd",
        unit_amount=int(payment_amount * 100),
        product_data={"name": "Payments"},
    )


def create_stripe_session(price):
    """Создает сессию на олпату в страйпе."""
    session = stripe.checkout.Session.create(
        success_url="http://127.0.0.1:8000/",
        line_items=[{"price": price.id, "quantity": 1}],
        mode="payment",
    )
    return session.id, session.url