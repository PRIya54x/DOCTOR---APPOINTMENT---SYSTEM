from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.decorators import role_required
from accounts.models import User
from doctors.models import AvailableSlot, DoctorProfile
from .forms import AppointmentBookingForm
from .models import Appointment


@role_required(User.Role.PATIENT)
def patient_dashboard(request):
	appointments = Appointment.objects.filter(patient=request.user).select_related(
		'slot__doctor__user', 'slot__doctor__specialization',
	)
	return render(request, 'appointments/patient_dashboard.html', {
		'appointments': appointments,
		'now': timezone.now(),
	})


@role_required(User.Role.DOCTOR)
def doctor_dashboard(request):
	profile = getattr(request.user, 'doctor_profile', None)
	appointments = Appointment.objects.none()
	if profile:
		appointments = Appointment.objects.filter(slot__doctor=profile).select_related(
			'patient', 'slot__doctor__specialization',
		)
	return render(request, 'appointments/doctor_dashboard.html', {
		'appointments': appointments,
		'profile': profile,
	})


@role_required(User.Role.PATIENT)
def book_appointment(request, slot_id):
	slot = get_object_or_404(
		AvailableSlot.objects.select_related('doctor__user', 'doctor__specialization'),
		pk=slot_id,
		doctor__is_approved=True,
		doctor__user__is_active=True,
		start_at__gt=timezone.now(),
	)
	form = AppointmentBookingForm(request.POST or None)
	if request.method == 'POST' and form.is_valid():
		try:
			with transaction.atomic():
				slot = AvailableSlot.objects.select_for_update().get(pk=slot.pk)
				appointment = form.save(commit=False)
				appointment.patient = request.user
				appointment.slot = slot
				appointment.status = Appointment.Status.ACCEPTED
				appointment.full_clean()
				appointment.save()
			messages.success(request, 'Your appointment is confirmed.')
			return redirect('appointments:patient_dashboard')
		except ValidationError as error:
			form.add_error(None, error)
		except IntegrityError:
			form.add_error(None, 'That appointment time was just booked. Please choose another time.')
	return render(request, 'appointments/book.html', {'form': form, 'slot': slot})


@role_required(User.Role.PATIENT)
def cancel_appointment(request, pk):
	appointment = get_object_or_404(
		Appointment.objects.select_related('slot'),
		pk=pk,
		patient=request.user,
	)
	if request.method == 'POST':
		if appointment.status not in Appointment.ACTIVE_STATUSES:
			messages.error(request, 'This appointment can no longer be cancelled.')
		elif appointment.slot.start_at <= timezone.now():
			messages.error(request, 'Past appointments cannot be cancelled.')
		else:
			appointment.status = Appointment.Status.CANCELLED
			appointment.save(update_fields=('status', 'updated_at'))
			messages.success(request, 'Your appointment has been cancelled.')
	return redirect('appointments:patient_dashboard')


@require_POST
def admin_cancel_appointment(request, pk):
	appointment = get_object_or_404(
		Appointment.objects.select_related('slot'),
		pk=pk,
	)
	if appointment.status not in Appointment.ACTIVE_STATUSES:
		messages.error(request, 'This appointment can no longer be cancelled.')
	elif appointment.slot.start_at <= timezone.now():
		messages.error(request, 'Past appointments cannot be cancelled.')
	else:
		appointment.status = Appointment.Status.CANCELLED
		appointment.save(update_fields=('status', 'updated_at'))
		messages.success(request, 'The appointment has been cancelled.')
	return redirect('admin_portal:dashboard')


@require_POST
def admin_remove_doctor(request, pk):
	profile = get_object_or_404(
		DoctorProfile.objects.select_related('user'),
		pk=pk,
	)
	profile.is_approved = False
	profile.save(update_fields=('is_approved',))
	profile.user.is_active = False
	profile.user.save(update_fields=('is_active',))
	messages.success(request, f'Dr. {profile.user.get_full_name() or profile.user.username} has been removed.')
	return redirect('admin_portal:dashboard')


@role_required(User.Role.DOCTOR)
def decide_appointment(request, pk):
	profile = get_object_or_404(DoctorProfile, user=request.user)
	appointment = get_object_or_404(
		Appointment.objects.select_related('slot'),
		pk=pk,
		slot__doctor=profile,
	)
	if request.method == 'POST':
		decision = request.POST.get('decision')
		if appointment.status != Appointment.Status.PENDING:
			messages.error(request, 'Only pending requests can be decided.')
		elif decision not in (Appointment.Status.ACCEPTED, Appointment.Status.REJECTED):
			messages.error(request, 'Choose accept or reject for this request.')
		else:
			appointment.status = decision
			try:
				appointment.full_clean()
				appointment.save(update_fields=('status', 'updated_at'))
				messages.success(request, f'Appointment {appointment.get_status_display().lower()}.')
			except ValidationError:
				messages.error(request, 'This appointment conflicts with another active booking.')
	return redirect('appointments:doctor_dashboard')


def admin_dashboard(request):
	appointments = Appointment.objects.select_related(
		'patient',
		'slot__doctor__user',
		'slot__doctor__specialization',
	).order_by('-created_at')
	active_doctors = DoctorProfile.objects.filter(is_approved=True, user__is_active=True)
	status_filter = request.GET.get('status', '').strip()
	if status_filter in Appointment.Status.values:
		appointments = appointments.filter(status=status_filter)
	return render(request, 'admin_portal/dashboard.html', {
		'appointments': appointments,
		'status_filter': status_filter,
		'status_choices': Appointment.Status.choices,
		'total_appointments': Appointment.objects.count(),
		'pending_appointments': Appointment.objects.filter(status=Appointment.Status.PENDING).count(),
		'total_doctors': active_doctors.count(),
		'doctors': active_doctors.select_related('user', 'specialization'),
		'now': timezone.now(),
	})
