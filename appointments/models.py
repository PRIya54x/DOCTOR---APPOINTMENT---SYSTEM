from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone

class Appointment(models.Model):
	class Status(models.TextChoices):
		PENDING = 'pending', 'Pending'
		ACCEPTED = 'accepted', 'Confirmed'
		REJECTED = 'rejected', 'Rejected'
		CANCELLED = 'cancelled', 'Cancelled'

	ACTIVE_STATUSES = (Status.PENDING, Status.ACCEPTED)

	patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='appointments')
	slot = models.ForeignKey('doctors.AvailableSlot', on_delete=models.PROTECT, related_name='appointments')
	status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
	reason = models.TextField(max_length=1000, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ('-created_at',)
		constraints = [
			models.UniqueConstraint(
				fields=('slot',),
				condition=Q(status__in=('pending', 'accepted')),
				name='unique_active_appointment_per_slot',
			),
		]

	def clean(self):
		errors = {}
		if self.patient_id and self.patient.role != 'patient':
			errors['patient'] = 'Only patient accounts can book appointments.'
		if self.status in self.ACTIVE_STATUSES and self.slot_id:
			if self.slot.start_at <= timezone.now():
				errors['slot'] = 'Past appointment times cannot be booked.'
			overlaps = Appointment.objects.filter(
				slot__doctor_id=self.slot.doctor_id,
				status__in=self.ACTIVE_STATUSES,
				slot__start_at__lt=self.slot.end_at,
				slot__end_at__gt=self.slot.start_at,
			).exclude(pk=self.pk)
			if overlaps.exists():
				errors['slot'] = 'This doctor already has an appointment at that time.'
			patient_overlaps = Appointment.objects.filter(
				patient_id=self.patient_id,
				status__in=self.ACTIVE_STATUSES,
				slot__start_at__lt=self.slot.end_at,
				slot__end_at__gt=self.slot.start_at,
			).exclude(pk=self.pk)
			if patient_overlaps.exists():
				errors['slot'] = 'You already have an appointment at that time.'
		if errors:
			raise ValidationError(errors)

	def __str__(self):
		return f'{self.patient} with {self.slot.doctor} on {self.slot.start_at:%b %d, %Y %H:%M}'
