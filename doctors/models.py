from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Specialization(models.Model):
	name = models.CharField(max_length=100, unique=True)
	description = models.CharField(max_length=240, blank=True)

	class Meta:
		ordering = ('name',)

	def __str__(self):
		return self.name


class DoctorProfile(models.Model):
	user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='doctor_profile')
	specialization = models.ForeignKey(Specialization, on_delete=models.PROTECT, related_name='doctors')
	bio = models.TextField(max_length=1600, blank=True)
	qualifications = models.CharField(max_length=240, blank=True)
	years_experience = models.PositiveSmallIntegerField(default=0)
	consultation_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0)
	clinic_address = models.CharField(max_length=240, blank=True)
	is_approved = models.BooleanField(default=False)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ('user__last_name', 'user__first_name')

	def __str__(self):
		return f'Dr. {self.user.get_full_name() or self.user.username}'


class AvailableSlot(models.Model):
	doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE, related_name='slots')
	start_at = models.DateTimeField()
	end_at = models.DateTimeField()
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ('start_at',)
		constraints = [
			models.UniqueConstraint(fields=('doctor', 'start_at'), name='unique_doctor_slot_start'),
		]

	def clean(self):
		errors = {}
		if self.start_at and self.start_at <= timezone.now():
			errors['start_at'] = 'Choose a future appointment time.'
		if self.start_at and self.end_at and self.end_at <= self.start_at:
			errors['end_at'] = 'The end time must be after the start time.'
		if self.doctor_id and self.start_at and self.end_at and self.end_at > self.start_at:
			overlaps = AvailableSlot.objects.filter(
				doctor_id=self.doctor_id,
				start_at__lt=self.end_at,
				end_at__gt=self.start_at,
			).exclude(pk=self.pk)
			if overlaps.exists():
				errors['start_at'] = 'This time overlaps another slot for this doctor.'
		if errors:
			raise ValidationError(errors)

	def __str__(self):
		return f'{self.doctor} - {self.start_at:%b %d, %Y %H:%M}'
