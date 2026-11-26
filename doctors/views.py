from django.contrib import messages
from django.db.models import CharField, Q, Value
from django.db.models.functions import Concat
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import role_required
from accounts.models import User
from appointments.models import Appointment
from .forms import AvailableSlotForm, DoctorCreateForm, DoctorProfileForm
from .models import AvailableSlot, DoctorProfile, Specialization


def doctor_list(request):
	doctors = DoctorProfile.objects.filter(
		is_approved=True,
		user__is_active=True,
	).select_related('user', 'specialization')
	query = request.GET.get('q', '').strip()[:100]
	specialization_id = request.GET.get('specialization', '')
	if query:
		search_query = query[3:].strip() if query.lower().startswith('dr.') else query
		if not search_query:
			search_query = query
		doctors = doctors.annotate(
			full_name=Concat(
				'user__first_name',
				Value(' '),
				'user__last_name',
				output_field=CharField(),
			)
		)
		doctors = doctors.filter(
			Q(user__first_name__icontains=search_query)
			| Q(user__last_name__icontains=search_query)
			| Q(user__username__icontains=search_query)
			| Q(specialization__name__icontains=search_query)
			| Q(full_name__icontains=search_query)
		)
	if specialization_id.isdigit():
		doctors = doctors.filter(specialization_id=specialization_id)
	return render(request, 'doctors/list.html', {
		'doctors': doctors,
		'specializations': Specialization.objects.all(),
		'query': query,
		'selected_specialization': specialization_id,
		'has_approved_doctors': DoctorProfile.objects.filter(is_approved=True, user__is_active=True).exists(),
	})


def doctor_detail(request, pk):
	doctor = get_object_or_404(
		DoctorProfile.objects.select_related('user', 'specialization'),
		pk=pk,
		is_approved=True,
		user__is_active=True,
	)
	slots = AvailableSlot.objects.filter(
		doctor=doctor,
		start_at__gt=timezone.now(),
	).exclude(appointments__status__in=Appointment.ACTIVE_STATUSES).distinct()
	return render(request, 'doctors/detail.html', {'doctor': doctor, 'slots': slots})


@role_required(User.Role.DOCTOR)
def manage_profile(request):
	profile = getattr(request.user, 'doctor_profile', None)
	form = DoctorProfileForm(request.POST or None, instance=profile)
	if request.method == 'POST' and form.is_valid():
		profile = form.save(commit=False)
		profile.user = request.user
		profile.save()
		messages.success(request, 'Your profile has been saved. It will appear in search after admin review.')
		return redirect('doctors:profile')
	return render(request, 'doctors/profile_form.html', {'form': form, 'profile': profile})


@role_required(User.Role.DOCTOR)
def manage_slots(request):
	profile = getattr(request.user, 'doctor_profile', None)
	if profile is None:
		messages.info(request, 'Complete your doctor profile before adding availability.')
		return redirect('doctors:profile')
	form = AvailableSlotForm(request.POST or None, doctor=profile)
	if request.method == 'POST' and form.is_valid():
		form.save()
		messages.success(request, 'Your availability has been added.')
		return redirect('doctors:slots')
	slots = profile.slots.filter(end_at__gt=timezone.now())
	return render(request, 'doctors/slots.html', {'form': form, 'slots': slots, 'profile': profile})


def add_doctor(request):
	form = DoctorCreateForm(request.POST or None)
	if request.method == 'POST' and form.is_valid():
		doctor = form.save()
		messages.success(request, f'Dr. {doctor.get_full_name() or doctor.username} has been added.')
		return redirect('admin_portal:dashboard')
	active_doctors = DoctorProfile.objects.filter(
		is_approved=True,
		user__is_active=True,
	).select_related('user', 'specialization')
	return render(request, 'admin_portal/add_doctor.html', {
		'form': form,
		'doctors': active_doctors,
	})


def manage_doctor_availability(request, pk):
	profile = get_object_or_404(
		DoctorProfile.objects.select_related('user', 'specialization'),
		pk=pk,
	)
	form = AvailableSlotForm(request.POST or None, doctor=profile)
	if request.method == 'POST' and form.is_valid():
		form.save()
		messages.success(request, f'Availability added for {profile}.')
		return redirect('admin_portal:doctor_availability', pk=profile.pk)
	slots = profile.slots.filter(end_at__gt=timezone.now())
	return render(request, 'admin_portal/availability.html', {
		'form': form,
		'profile': profile,
		'slots': slots,
	})
