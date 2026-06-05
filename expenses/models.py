from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone


# Category -> chart/badge color. Keys must match Category values below.
CATEGORY_COLORS = {
    "FOOD": "#ef6f53",
    "GROCERIES": "#3fae7a",
    "TRANSPORT": "#4a8fe7",
    "SHOPPING": "#c879d6",
    "BILLS": "#e0a72e",
    "ENTERTAINMENT": "#7d6cf0",
    "HEALTH": "#e05c8a",
    "EDUCATION": "#2bb6b6",
    "OTHER": "#8a90a6",
}


class Expense(models.Model):
    class Category(models.TextChoices):
        FOOD = "FOOD", "Food & Dining"
        GROCERIES = "GROCERIES", "Groceries"
        TRANSPORT = "TRANSPORT", "Transport"
        SHOPPING = "SHOPPING", "Shopping"
        BILLS = "BILLS", "Bills & Utilities"
        ENTERTAINMENT = "ENTERTAINMENT", "Entertainment"
        HEALTH = "HEALTH", "Health"
        EDUCATION = "EDUCATION", "Education"
        OTHER = "OTHER", "Other"

    class PaymentMethod(models.TextChoices):
        UPI = "UPI", "UPI"
        CARD = "CARD", "Card"
        CASH = "CASH", "Cash"
        OTHER = "OTHER", "Other"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="expenses"
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.OTHER)
    description = models.CharField(max_length=200, blank=True)
    payment_method = models.CharField(
        max_length=10, choices=PaymentMethod.choices, default=PaymentMethod.UPI
    )
    date = models.DateField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"{self.amount} · {self.get_category_display()}"

    def get_absolute_url(self):
        return reverse("expense_detail", kwargs={"pk": self.pk})

    @property
    def color(self):
        return CATEGORY_COLORS.get(self.category, "#8a90a6")
