from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.db.models import Q
from django.utils import timezone
from .models import Vehicle, Mechanic, ServiceRecord, Part, ServicePart
from .forms import VehicleForm, MechanicForm, ServiceRecordForm, PartForm, ServicePartForm
from datetime import timedelta

def user_login(request):
    """Login view using username/password (Django auth)."""
    if request.user.is_authenticated:
        return redirect('fleet:dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, "Logged in successfully.")
            return redirect('fleet:dashboard')
        else:
            messages.error(request, "Invalid credentials.")
    return render(request, 'fleet/login.html')

@login_required
def user_logout(request):
    """Logout and redirect to login."""
    logout(request)
    messages.info(request, "Logged out.")
    return redirect('fleet:login')

@login_required
def dashboard(request):
    """
    Dashboard showing counts, total maintenance costs, upcoming services within 7 days.
    """
    total_vehicles = Vehicle.objects.count()
    active_vehicles = Vehicle.objects.filter(status=Vehicle.STATUS_ACTIVE).count()
    repair_vehicles = Vehicle.objects.filter(status=Vehicle.STATUS_REPAIR).count()
    total_maintenance_costs = ServiceRecord.objects.aggregate(total=Sum('cost'))['total'] or 0

    today = timezone.now().date()
    upcoming_threshold = today + timedelta(days=7)
    upcoming_services = ServiceRecord.objects.filter(next_service_date__range=(today, upcoming_threshold)).select_related('vehicle').order_by('next_service_date')

    context = {
        'total_vehicles': total_vehicles,
        'active_vehicles': active_vehicles,
        'repair_vehicles': repair_vehicles,
        'total_maintenance_costs': total_maintenance_costs,
        'upcoming_services': upcoming_services,
    }
    return render(request, 'fleet/dashboard.html', context)

# ---------------- Vehicles ----------------
@login_required
def vehicle_list(request):
    """
    List vehicles with search and filter.
    """
    q = request.GET.get('q', '')
    status = request.GET.get('status', '')
    vehicles = Vehicle.objects.all()
    if q:
        vehicles = vehicles.filter(Q(registration_number__icontains=q) | Q(vehicle_make__icontains=q) | Q(vehicle_model__icontains=q))
    if status:
        vehicles = vehicles.filter(status=status)
    vehicles = vehicles.order_by('registration_number')
    return render(request, 'fleet/vehicle_list.html', {'vehicles': vehicles, 'q': q, 'status': status})

@login_required
def vehicle_create(request):
    """Create new vehicle."""
    if request.method == 'POST':
        form = VehicleForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, "Vehicle added.")
                return redirect('fleet:vehicle_list')
            except Exception as e:
                messages.error(request, f"Error adding vehicle: {e}")
    else:
        form = VehicleForm()
    return render(request, 'fleet/vehicle_form.html', {'form': form, 'title': 'Add Vehicle'})

@login_required
def vehicle_update(request, pk):
    """Edit vehicle."""
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if request.method == 'POST':
        form = VehicleForm(request.POST, instance=vehicle)
        if form.is_valid():
            form.save()
            messages.success(request, "Vehicle updated.")
            return redirect('fleet:vehicle_detail', pk=vehicle.pk)
    else:
        form = VehicleForm(instance=vehicle)
    return render(request, 'fleet/vehicle_form.html', {'form': form, 'title': 'Edit Vehicle'})

@login_required
def vehicle_delete(request, pk):
    """Delete vehicle with confirmation."""
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if request.method == 'POST':
        vehicle.delete()
        messages.success(request, "Vehicle deleted.")
        return redirect('fleet:vehicle_list')
    return render(request, 'fleet/confirm_delete.html', {'object': vehicle, 'cancel_url': '/vehicles/'})

@login_required
def vehicle_detail(request, pk):
    """Show vehicle details and service history."""
    vehicle = get_object_or_404(Vehicle, pk=pk)
    service_history = ServiceRecord.objects.filter(vehicle=vehicle).select_related('mechanic').prefetch_related('servicepart_set__part').order_by('-service_date')
    total_cost = vehicle.get_total_maintenance_cost()
    due, next_date = vehicle.is_service_due()
    return render(request, 'fleet/vehicle_detail.html', {
        'vehicle': vehicle,
        'service_history': service_history,
        'total_cost': total_cost,
        'service_due': due,
        'next_date': next_date
    })

# ---------------- Mechanics ----------------
@login_required
def mechanic_list(request):
    mechanics = Mechanic.objects.all().order_by('name')
    return render(request, 'fleet/mechanic_list.html', {'mechanics': mechanics})

@login_required
def mechanic_create(request):
    if request.method == 'POST':
        form = MechanicForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Mechanic added.")
            return redirect('fleet:mechanic_list')
    else:
        form = MechanicForm()
    return render(request, 'fleet/mechanic_form.html', {'form': form, 'title': 'Add Mechanic'})

@login_required
def mechanic_update(request, pk):
    mech = get_object_or_404(Mechanic, pk=pk)
    if request.method == 'POST':
        form = MechanicForm(request.POST, instance=mech)
        if form.is_valid():
            form.save()
            messages.success(request, "Mechanic updated.")
            return redirect('fleet:mechanic_list')
    else:
        form = MechanicForm(instance=mech)
    return render(request, 'fleet/mechanic_form.html', {'form': form, 'title': 'Edit Mechanic'})

@login_required
def mechanic_delete(request, pk):
    mech = get_object_or_404(Mechanic, pk=pk)
    if request.method == 'POST':
        mech.delete()
        messages.success(request, "Mechanic deleted.")
        return redirect('fleet:mechanic_list')
    return render(request, 'fleet/confirm_delete.html', {'object': mech, 'cancel_url': '/mechanics/'})

# ---------------- Services ----------------
@login_required
def service_list(request):
    q = request.GET.get('q', '')
    vehicle_reg = request.GET.get('vehicle', '')
    typ = request.GET.get('type', '')
    start = request.GET.get('start', '')
    end = request.GET.get('end', '')
    services = ServiceRecord.objects.select_related('vehicle', 'mechanic').all()
    if q:
        services = services.filter(Q(description__icontains=q) | Q(vehicle__registration_number__icontains=q))
    if vehicle_reg:
        services = services.filter(vehicle__registration_number__icontains=vehicle_reg)
    if typ:
        services = services.filter(service_type=typ)
    if start:
        services = services.filter(service_date__gte=start)
    if end:
        services = services.filter(service_date__lte=end)
    services = services.order_by('-service_date')
    return render(request, 'fleet/service_list.html', {'services': services})

@login_required
def service_create(request):
    if request.method == 'POST':
        form = ServiceRecordForm(request.POST)
        if form.is_valid():
            service = form.save()
            # handle parts if provided via POST arrays
            part_ids = request.POST.getlist('part_id')
            part_qties = request.POST.getlist('part_qty')
            for pid, qty in zip(part_ids, part_qties):
                try:
                    part = Part.objects.get(pk=int(pid))
                    sp = ServicePart(service=service, part=part, quantity=int(qty))
                    sp.save()
                except Exception:
                    continue
            messages.success(request, "Service record added.")
            return redirect('fleet:service_list')
    else:
        form = ServiceRecordForm(initial={'service_date': timezone.now().date()})
    parts = Part.objects.all()
    return render(request, 'fleet/service_form.html', {'form': form, 'parts': parts, 'title': 'Add Service'})

@login_required
def service_update(request, pk):
    service = get_object_or_404(ServiceRecord, pk=pk)
    if request.method == 'POST':
        form = ServiceRecordForm(request.POST, instance=service)
        if form.is_valid():
            form.save()
            messages.success(request, "Service updated.")
            return redirect('fleet:service_list')
    else:
        form = ServiceRecordForm(instance=service)
    parts = Part.objects.all()
    service_parts = service.servicepart_set.select_related('part').all()
    return render(request, 'fleet/service_form.html', {'form': form, 'parts': parts, 'service_parts': service_parts, 'title': 'Edit Service'})

@login_required
def service_delete(request, pk):
    service = get_object_or_404(ServiceRecord, pk=pk)
    if request.method == 'POST':
        service.delete()
        messages.success(request, "Service deleted.")
        return redirect('fleet:service_list')
    return render(request, 'fleet/confirm_delete.html', {'object': service, 'cancel_url': '/services/'})

# ---------------- Parts ----------------
@login_required
def part_list(request):
    cat = request.GET.get('category', '')
    parts = Part.objects.all()
    if cat:
        parts = parts.filter(part_category__icontains=cat)
    return render(request, 'fleet/parts_list.html', {'parts': parts})

@login_required
def part_create(request):
    if request.method == 'POST':
        form = PartForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Part added.")
            return redirect('fleet:part_list')
    else:
        form = PartForm()
    return render(request, 'fleet/parts_form.html', {'form': form, 'title': 'Add Part'})

@login_required
def part_update(request, pk):
    part = get_object_or_404(Part, pk=pk)
    if request.method == 'POST':
        form = PartForm(request.POST, instance=part)
        if form.is_valid():
            form.save()
            messages.success(request, "Part updated.")
            return redirect('fleet:part_list')
    else:
        form = PartForm(instance=part)
    return render(request, 'fleet/parts_form.html', {'form': form, 'title': 'Edit Part'})

@login_required
def part_delete(request, pk):
    part = get_object_or_404(Part, pk=pk)
    if request.method == 'POST':
        part.delete()
        messages.success(request, "Part deleted.")
        return redirect('fleet:part_list')
    return render(request, 'fleet/confirm_delete.html', {'object': part, 'cancel_url': '/parts/'})

# ---------------- Reports ----------------
@login_required
def reports(request):
    """
    Reports: monthly maintenance costs, most used parts, high maintenance vehicles.
    Filters: optional date range, vehicle, service type.
    """
    start = request.GET.get('start')
    end = request.GET.get('end')
    vehicle_reg = request.GET.get('vehicle')
    service_type = request.GET.get('service_type')

    services = ServiceRecord.objects.all()
    if start:
        services = services.filter(service_date__gte=start)
    if end:
        services = services.filter(service_date__lte=end)
    if vehicle_reg:
        services = services.filter(vehicle__registration_number__icontains=vehicle_reg)
    if service_type:
        services = services.filter(service_type=service_type)

    # Monthly costs grouped by year-month
    from django.db.models.functions import TruncMonth
    monthly = services.annotate(month=TruncMonth('service_date')).values('month').annotate(total=Sum('cost')).order_by('month')

    # Most frequently replaced parts
    parts_usage = Part.objects.annotate(usage_count=Sum('servicepart__quantity')).order_by('-usage_count')[:10]

    # High maintenance vehicles
    vehicles_costs = Vehicle.objects.annotate(total_cost=Sum('servicerecord__cost')).order_by('-total_cost')[:10]

    return render(request, 'fleet/reports.html', {
        'monthly': monthly,
        'parts_usage': parts_usage,
        'vehicles_costs': vehicles_costs,
        'filters': {'start': start, 'end': end, 'vehicle': vehicle_reg, 'service_type': service_type},
    })
