from django.contrib import admin
from .models import Vehicle, Mechanic, Part, ServiceRecord, ServicePart

class ServicePartInline(admin.TabularInline):
    model = ServicePart
    extra = 1
    readonly_fields = ('total_cost',)

@admin.register(ServiceRecord)
class ServiceRecordAdmin(admin.ModelAdmin):
    list_display = ('id', 'vehicle', 'service_date', 'service_type', 'mechanic', 'cost')
    list_filter = ('service_type', 'service_date')
    search_fields = ('vehicle__registration_number', 'description')
    inlines = [ServicePartInline]
    list_select_related = ('vehicle', 'mechanic')

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('registration_number', 'vehicle_make', 'vehicle_model', 'year', 'mileage', 'status')
    list_filter = ('status', 'vehicle_make')
    search_fields = ('registration_number', 'vehicle_make', 'vehicle_model')

@admin.register(Mechanic)
class MechanicAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'email', 'specialization', 'created_at')
    search_fields = ('name', 'email')

@admin.register(Part)
class PartAdmin(admin.ModelAdmin):
    list_display = ('part_name', 'part_category', 'unit_price', 'created_at')
    list_filter = ('part_category',)
    search_fields = ('part_name',)

@admin.register(ServicePart)
class ServicePartAdmin(admin.ModelAdmin):
    list_display = ('service', 'part', 'quantity', 'total_cost')
    search_fields = ('service__vehicle__registration_number', 'part__part_name')
