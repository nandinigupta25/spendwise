"""Populate a demo user with realistic expenses across the last few months.

Usage:  python manage.py seed_demo   ->  log in as 'demo' / 'demopass123'
"""
import random
from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from expenses.models import Expense

PRESETS = [
    ("FOOD", "UPI", (120, 600), ["Lunch", "Dinner out", "Cafe", "Snacks", "Swiggy order"]),
    ("GROCERIES", "CARD", (300, 1800), ["BigBasket", "Vegetables", "Monthly groceries"]),
    ("TRANSPORT", "UPI", (40, 400), ["Auto", "Metro", "Petrol", "Uber"]),
    ("SHOPPING", "CARD", (400, 3000), ["T-shirt", "Headphones", "Books", "Shoes"]),
    ("BILLS", "UPI", (200, 1500), ["Electricity", "Wifi", "Phone recharge", "Rent share"]),
    ("ENTERTAINMENT", "CARD", (150, 900), ["Movie", "Netflix", "Concert", "Game"]),
    ("HEALTH", "CASH", (100, 1200), ["Pharmacy", "Doctor visit", "Gym"]),
    ("EDUCATION", "CARD", (500, 4000), ["Udemy course", "Notebook", "Exam fee"]),
    ("OTHER", "OTHER", (50, 500), ["Misc", "Gift", "Donation"]),
]


class Command(BaseCommand):
    help = "Create a demo user with sample expenses."

    def handle(self, *args, **options):
        user, created = User.objects.get_or_create(username="demo")
        if created:
            user.set_password("demopass123")
            user.save()
        user.expenses.all().delete()
        today = timezone.localdate()
        random.seed(42)
        n = 0
        # spread expenses across ~150 days
        for days_ago in range(0, 150):
            d = today - timedelta(days=days_ago)
            # 0-2 expenses per day
            for _ in range(random.randint(0, 2)):
                cat, method, (lo, hi), notes = random.choice(PRESETS)
                Expense.objects.create(
                    user=user,
                    amount=Decimal(random.randint(lo, hi)),
                    category=cat,
                    payment_method=method,
                    description=random.choice(notes),
                    date=d,
                )
                n += 1
        self.stdout.write(self.style.SUCCESS(
            f"Seeded {n} expenses for 'demo'. Log in as 'demo' / 'demopass123'."
        ))
