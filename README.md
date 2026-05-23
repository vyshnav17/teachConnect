# Teach Connect

Educational recruitment consultancy web app — Django + Tailwind CSS + Razorpay.

## Project structure

```
teachConnect/
├── manage.py
├── requirements.txt
├── .env.example
├── core/                    # Main app
│   ├── models.py            # Candidate, SuccessStory, PaymentTransaction
│   ├── views.py             # Landing, registration, Razorpay verify
│   ├── urls.py
│   ├── admin.py
│   └── forms.py
├── teachconnect/            # Project settings
│   ├── settings.py
│   └── urls.py
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── register.html
│   ├── checkout.html
│   └── legal/
└── media/                   # Success story photos (created on upload)
```

## Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# Add RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET from https://dashboard.razorpay.com
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Visit http://127.0.0.1:8000/ and http://127.0.0.1:8000/admin/

## Razorpay

1. Create a Razorpay account and use **Test Mode** keys in `.env`.
2. Registration creates an order for ₹1,000 (100000 paise).
3. After checkout, the client posts payment IDs to `/payment/verify/` for signature verification.

## Admin

Add **Success Story** entries in Django Admin and set **Is published** to show them on the homepage.
