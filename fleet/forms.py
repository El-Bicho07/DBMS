from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Vehicle, Mechanic, ServiceRecord, Part, ServicePart

class BootstrapModelForm(forms.ModelForm):
    """
    Base Form to add Bootstrap classes to fields.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            css = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = (css + ' form-control').strip()

class VehicleForm(BootstrapModelForm):
    class Meta:
        model = Vehicle
        fields = ['registration_number', 'vehicle_make', 'vehicle_model', 'year', 'mileage', 'status']

    def clean_year(self):
        year = self.cleaned_data.get('year')
        current_year = timezone.now().year
        if year < 1900 or year > current_year + 1:
            raise ValidationError("Enter a valid vehicle year.")
        return year

class MechanicForm(BootstrapModelForm):
    class Meta:
        model = Mechanic
        fields = ['name', 'phone', 'email', 'specialization']

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not phone.isdigit() or len(phone) < 7:
            raise ValidationError("Enter a valid phone number (digits only).")
        return phone

class PartForm(BootstrapModelForm):
    class Meta:
        model = Part
        fields = ['part_name', 'part_category', 'unit_price']

    def clean_unit_price(self):
        price = self.cleaned_data.get('unit_price')
        if price <= 0:
            raise ValidationError("Unit price must be positive.")
        return price

class ServicePartForm(forms.ModelForm):
    class Meta:
        model = ServicePart
        fields = ['part', 'quantity']
        widgets = {'quantity': forms.NumberInput(attrs={'min': 1})}

class ServiceRecordForm(BootstrapModelForm):
    service_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    next_service_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))

    class Meta:
        model = ServiceRecord
        fields = ['vehicle', 'service_date', 'service_type', 'description', 'mechanic', 'cost', 'next_service_date']

    def clean_cost(self):
        cost = self.cleaned_data.get('cost')
        if cost is None or cost < 0:
            raise ValidationError("Cost must be a positive number.")
        return cost

    def clean(self):
        cleaned = super().clean()
        sd = cleaned.get('service_date')
        nd = cleaned.get('next_service_date')
        if sd and nd and nd <= sd:
            raise ValidationError("Next service date must be after service date.")
        return cleaned
