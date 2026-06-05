from django import forms
from .models import Expense


class DateInput(forms.DateInput):
    input_type = "date"


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ["amount", "category", "description", "payment_method", "date"]
        widgets = {
            "date": DateInput(),
            "amount": forms.NumberInput(attrs={"step": "0.01", "min": "0", "placeholder": "0.00"}),
            "description": forms.TextInput(attrs={"placeholder": "e.g. Lunch with friends"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = (css + " field-input").strip()

    def clean_amount(self):
        amount = self.cleaned_data["amount"]
        if amount is not None and amount <= 0:
            raise forms.ValidationError("Amount must be greater than zero.")
        return amount


class CSVImportForm(forms.Form):
    csv_file = forms.FileField(
        label="CSV file",
        help_text="Columns: date, amount, category, description, payment_method",
        widget=forms.ClearableFileInput(attrs={"accept": ".csv", "class": "field-input"}),
    )
