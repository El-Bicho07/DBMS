from decimal import Decimal
from django.db import models
from django.utils import timezone
from django.db.models import Sum, Q
from django.urls import reverse

class Vehicle(models.Model):
    STATUS_ACTIVE = 'Active'
    STATUS_INACTIVE = 'Inactive'
    STATUS_REPAIR = 'Under Repair'
    STATUS_CHOICES = [
        (STATUS_ACTIVE, 'Active'),
        (STATUS_INACTIVE, 'Inactive'),
        (STATUS_REPAIR, 'Under Repair'),
    ]

    registration_number = models.CharField(max_length=20, primary_key=True)
    vehicle_make = models.CharField(max_length=50, db_index=True)
    vehicle_model = models.CharField(max_length=50, db_index=True)
    year = models.IntegerField()
    mileage = models.IntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE, db_index=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['vehicle_make', 'vehicle_model']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return self.registration_number

    def get_total_maintenance_cost(self):
        """Return total cost of services for this vehicle."""
        total = self.servicerecord_set.aggregate(total=Sum('cost'))['total'] or Decimal('0.00')
        return total

    def is_service_due(self):
        """
        Determine if vehicle has a next_service_date within next 7 days.
        Return tuple (bool, next_date) where bool True if due soon.
        """
        from django.utils import timezone
        today = timezone.now().date()
        upcoming = self.servicerecord_set.filter(next_service_date__isnull=False).order_by('next_service_date').first()
        if upcoming and (today <= upcoming.next_service_date <= (today + timezone.timedelta(days=7))):
            return True, upcoming.next_service_date
        return False, None

class Mechanic(models.Model):
    name = models.CharField(max_length=100, db_index=True)
    phone = models.CharField(max_length=20)
    email = models.EmailField(unique=True, db_index=True)
    specialization = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_total_services(self):
        """Return count of services performed by this mechanic."""
        return self.servicerecord_set.count()

class Part(models.Model):
    part_name = models.CharField(max_length=100, db_index=True)
    part_category = models.CharField(max_length=50, db_index=True)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['part_name']

    def __str__(self):
        return self.part_name

    def get_usage_count(self):
        """Return the total quantity used across all services."""
        return self.servicepart_set.aggregate(total=Sum('quantity'))['total'] or 0

class ServiceRecord(models.Model):
    SERVICE_ROUTINE = 'Routine'
    SERVICE_REPAIR = 'Repair'
    SERVICE_EMERGENCY = 'Emergency'
    SERVICE_CHOICES = [
        (SERVICE_ROUTINE, 'Routine'),
        (SERVICE_REPAIR, 'Repair'),
        (SERVICE_EMERGENCY, 'Emergency'),
    ]

    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE)
    service_date = models.DateField()
    service_type = models.CharField(max_length=20, choices=SERVICE_CHOICES, db_index=True)
    description = models.TextField(blank=True)
    mechanic = models.ForeignKey(Mechanic, on_delete=models.SET_NULL, null=True, blank=True)
    cost = models.DecimalField(max_digits=12, decimal_places=2)
    next_service_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-service_date']
        indexes = [
            models.Index(fields=['service_date']),
            models.Index(fields=['service_type']),
        ]

    def __str__(self):
        return f"Service {self.pk} - {self.vehicle}"

    def parts_total(self):
        """Sum of all ServicePart total_costs for this service."""
        return self.servicepart_set.aggregate(total=Sum('total_cost'))['total'] or Decimal('0.00')

class ServicePart(models.Model):
    service = models.ForeignKey(ServiceRecord, on_delete=models.CASCADE)
    part = models.ForeignKey(Part, on_delete=models.PROTECT)
    quantity = models.IntegerField()
    total_cost = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        unique_together = ('service', 'part')

    def __str__(self):
        return f"{self.part.part_name} x{self.quantity} for {self.service}"

    def save(self, *args, **kwargs):
        """
        Auto-calculate total_cost before saving: unit_price * quantity
        """
        try:
            self.total_cost = (self.part.unit_price * self.quantity)
        except Exception:
            self.total_cost = 0
        super().save(*args, **kwargs)
