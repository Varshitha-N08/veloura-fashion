# Veloura — Django fashion storefront

A starter Django e-commerce website inspired by multi-category fashion marketplaces. It includes account registration/login, product browsing/search/filtering, wishlist, cart, checkout, order history, returns requests, size guide, payment-method selection, and order-confirmation email.

## Run locally
1. Python 3.10+ recommended.
2. `python -m venv .venv` then activate it.
3. `pip install -r requirements.txt`
4. `python manage.py migrate`
5. `python manage.py seed_demo`
6. `python manage.py runserver`
7. Open http://127.0.0.1:8000/

Demo admin: create your own with `python manage.py createsuperuser`, then manage products/orders at `/admin/`.

## Email
By default, order confirmation messages are printed in the runserver terminal (safe for local development). For real email, configure SMTP environment variables from `.env.example` in your shell and set `EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend`. For Gmail, use an App Password, not your account password.

## Payments and deployment
The checkout currently records a selected payment method and creates an order; it does **not** collect card details or charge money. Integrate a provider such as Razorpay/Stripe using its official server-side SDK and webhook verification before accepting live payments. Set `DEBUG=False`, a strong `SECRET_KEY`, HTTPS, secure cookies, and production database/static hosting before deployment.
