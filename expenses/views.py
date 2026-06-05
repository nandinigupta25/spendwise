import csv
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView,
)

from .models import Expense, CATEGORY_COLORS
from .forms import ExpenseForm, CSVImportForm


def _month_start(d):
    return d.replace(day=1)


def _prev_month_start(d):
    first = d.replace(day=1)
    return (first - timedelta(days=1)).replace(day=1)


class OwnerMixin(LoginRequiredMixin):
    model = Expense

    def get_queryset(self):
        return Expense.objects.filter(user=self.request.user)


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "expenses/dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        qs = Expense.objects.filter(user=self.request.user)
        today = timezone.localdate()
        m_start = _month_start(today)
        pm_start = _prev_month_start(today)

        def total(queryset):
            return queryset.aggregate(s=Sum("amount"))["s"] or Decimal("0")

        this_month = total(qs.filter(date__gte=m_start))
        last_month = total(qs.filter(date__gte=pm_start, date__lt=m_start))
        ctx["this_month"] = this_month
        ctx["last_month"] = last_month
        ctx["all_time"] = total(qs)
        ctx["count"] = qs.count()

        # Month-over-month change
        if last_month:
            change = (this_month - last_month) / last_month * 100
            ctx["mom_change"] = round(change, 1)
            ctx["mom_up"] = change > 0
        else:
            ctx["mom_change"] = None

        # Average per day so far this month
        days_elapsed = today.day
        ctx["avg_per_day"] = round(this_month / days_elapsed, 2) if days_elapsed else Decimal("0")

        # Category breakdown (this month) -> pie chart + biggest category
        cat_rows = (
            qs.filter(date__gte=m_start)
            .values("category")
            .annotate(total=Sum("amount"))
            .order_by("-total")
        )
        labels_map = dict(Expense.Category.choices)
        ctx["category_breakdown"] = [
            {
                "key": r["category"],
                "label": labels_map.get(r["category"], r["category"]),
                "total": r["total"],
                "color": CATEGORY_COLORS.get(r["category"], "#8a90a6"),
            }
            for r in cat_rows
        ]
        ctx["pie_labels"] = [c["label"] for c in ctx["category_breakdown"]]
        ctx["pie_values"] = [float(c["total"]) for c in ctx["category_breakdown"]]
        ctx["pie_colors"] = [c["color"] for c in ctx["category_breakdown"]]
        ctx["biggest"] = ctx["category_breakdown"][0] if ctx["category_breakdown"] else None

        # 6-month trend (bar chart)
        six_start = _month_start(today)
        for _ in range(5):
            six_start = _prev_month_start(six_start)
        trend = (
            qs.filter(date__gte=six_start)
            .annotate(m=TruncMonth("date"))
            .values("m")
            .annotate(total=Sum("amount"))
            .order_by("m")
        )
        trend_map = {row["m"].strftime("%Y-%m"): float(row["total"]) for row in trend}
        months, values = [], []
        cursor = six_start
        for _ in range(6):
            key = cursor.strftime("%Y-%m")
            months.append(cursor.strftime("%b"))
            values.append(trend_map.get(key, 0))
            # advance one month
            nxt = (cursor.replace(day=28) + timedelta(days=7)).replace(day=1)
            cursor = nxt
        ctx["trend_labels"] = months
        ctx["trend_values"] = values

        ctx["recent"] = qs[:6]
        return ctx


class ExpenseListView(OwnerMixin, ListView):
    template_name = "expenses/expense_list.html"
    context_object_name = "expenses"
    paginate_by = 12

    def get_queryset(self):
        qs = super().get_queryset()
        self.search = self.request.GET.get("q", "").strip()
        self.category = self.request.GET.get("category", "").strip()
        if self.search:
            qs = qs.filter(description__icontains=self.search)
        if self.category:
            qs = qs.filter(category=self.category)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["search"] = self.search
        ctx["current_category"] = self.category
        ctx["category_choices"] = Expense.Category.choices
        ctx["filtered_total"] = self.get_queryset().aggregate(s=Sum("amount"))["s"] or 0
        return ctx


class ExpenseDetailView(OwnerMixin, DetailView):
    template_name = "expenses/expense_detail.html"
    context_object_name = "expense"


class ExpenseCreateView(OwnerMixin, CreateView):
    form_class = ExpenseForm
    template_name = "expenses/expense_form.html"
    success_url = reverse_lazy("expense_list")

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Expense added.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Add Expense"
        return ctx


class ExpenseUpdateView(OwnerMixin, UpdateView):
    form_class = ExpenseForm
    template_name = "expenses/expense_form.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Edit Expense"
        return ctx


class ExpenseDeleteView(OwnerMixin, DeleteView):
    template_name = "expenses/expense_confirm_delete.html"
    success_url = reverse_lazy("expense_list")
    context_object_name = "expense"


@login_required
def export_csv(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="expenses.csv"'
    writer = csv.writer(response)
    writer.writerow(["date", "amount", "category", "description", "payment_method"])
    for e in Expense.objects.filter(user=request.user):
        writer.writerow([e.date.isoformat(), e.amount, e.category, e.description, e.payment_method])
    return response


@login_required
def import_csv(request):
    if request.method == "POST":
        form = CSVImportForm(request.POST, request.FILES)
        if form.is_valid():
            f = form.cleaned_data["csv_file"]
            if not f.name.lower().endswith(".csv"):
                messages.error(request, "Please upload a .csv file.")
                return redirect("import_csv")
            try:
                decoded = f.read().decode("utf-8-sig").splitlines()
            except UnicodeDecodeError:
                messages.error(request, "Could not read the file. Make sure it's UTF-8 CSV.")
                return redirect("import_csv")

            reader = csv.DictReader(decoded)
            valid_cats = set(Expense.Category.values)
            label_to_key = {v.lower(): k for k, v in Expense.Category.choices}
            valid_methods = set(Expense.PaymentMethod.values)
            created, errors = 0, 0
            objs = []
            for row in reader:
                try:
                    raw_amt = (row.get("amount") or "").strip()
                    amount = Decimal(raw_amt)
                    if amount <= 0:
                        raise InvalidOperation
                    raw_date = (row.get("date") or "").strip()
                    d = date.fromisoformat(raw_date)
                    cat = (row.get("category") or "OTHER").strip()
                    cat = cat.upper() if cat.upper() in valid_cats else label_to_key.get(cat.lower(), "OTHER")
                    method = (row.get("payment_method") or "UPI").strip().upper()
                    if method not in valid_methods:
                        method = "OTHER"
                    objs.append(Expense(
                        user=request.user, amount=amount, category=cat,
                        description=(row.get("description") or "").strip()[:200],
                        payment_method=method, date=d,
                    ))
                    created += 1
                except (InvalidOperation, ValueError, TypeError):
                    errors += 1
            Expense.objects.bulk_create(objs)
            msg = f"Imported {created} expense(s)."
            if errors:
                msg += f" Skipped {errors} row(s) with bad data."
            messages.success(request, msg)
            return redirect("expense_list")
    else:
        form = CSVImportForm()
    return render(request, "expenses/import.html", {"form": form})
