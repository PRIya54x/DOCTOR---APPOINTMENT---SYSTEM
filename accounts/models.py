from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
	class Role(models.TextChoices):
		PATIENT = 'patient', 'Patient'
		DOCTOR = 'doctor', 'Doctor'
		ADMIN = 'admin', 'Admin'

	role = models.CharField(max_length=12, choices=Role.choices, default=Role.PATIENT)

	def save(self, *args, **kwargs):
		if self.is_superuser:
			self.role = self.Role.ADMIN
		super().save(*args, **kwargs)
