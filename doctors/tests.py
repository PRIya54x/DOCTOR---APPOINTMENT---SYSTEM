from datetime import timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from .models import AvailableSlot, DoctorProfile, Specialization


class DoctorDirectoryTests(TestCase):
	def setUp(self):
		specialization, _ = Specialization.objects.get_or_create(name='Family Medicine')
		doctor_user = User.objects.create_user(
			username='jordan_lee',
			password='LimeTree-Clinic-8246',
			first_name='Jordan',
			last_name='Lee',
			role=User.Role.DOCTOR,
		)
		DoctorProfile.objects.create(
			user=doctor_user,
			specialization=specialization,
			bio='Practical, patient-centered family care.',
			is_approved=True,
		)
		pending_user = User.objects.create_user(
			username='pending_doctor',
			password='LimeTree-Clinic-8246',
			first_name='Pending',
			last_name='Doctor',
			role=User.Role.DOCTOR,
		)
		DoctorProfile.objects.create(user=pending_user, specialization=specialization)

	def test_directory_search_returns_approved_matching_doctors(self):
		response = self.client.get(reverse('doctors:list'), {'q': 'family'})

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'Dr. Jordan Lee')
		self.assertNotContains(response, 'Dr. Pending Doctor')

	def test_specialty_selection_shows_only_approved_doctors_for_that_specialty(self):
		cardiology = Specialization.objects.get(name='Cardiology')
		cardiologist_user = User.objects.create_user(
			username='cardiologist',
			password='LimeTree-Clinic-8246',
			first_name='Casey',
			last_name='Heart',
			role=User.Role.DOCTOR,
		)
		DoctorProfile.objects.create(
			user=cardiologist_user,
			specialization=cardiology,
			is_approved=True,
		)

		response = self.client.get(reverse('doctors:list'), {'specialization': cardiology.pk})

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'Dr. Casey Heart')
		self.assertNotContains(response, 'Dr. Jordan Lee')
		self.assertContains(response, 'onchange="this.form.submit()"')

	def test_directory_search_matches_full_name_with_optional_title(self):
		doctor = DoctorProfile.objects.get(user__username='jordan_lee')

		for query in ('Jordan Lee', 'Dr. Jordan Lee'):
			with self.subTest(query=query):
				response = self.client.get(reverse('doctors:list'), {'q': query})

				self.assertEqual(list(response.context['doctors']), [doctor])

	def test_doctor_profile_is_available_for_approved_doctor(self):
		doctor = DoctorProfile.objects.get(user__username='jordan_lee')
		start_at = timezone.now() + timedelta(days=2)
		AvailableSlot.objects.create(
			doctor=doctor,
			start_at=start_at,
			end_at=start_at + timedelta(minutes=30),
		)

		response = self.client.get(reverse('doctors:detail', args=[doctor.pk]))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'Practical, patient-centered family care.')
		self.assertContains(response, 'Book appointment')
		self.assertContains(response, 'Sign in to book')

		patient = User.objects.create_user(
			username='booking_patient',
			password='LimeTree-Clinic-8246',
			role=User.Role.PATIENT,
		)
		self.client.force_login(patient)
		response = self.client.get(reverse('doctors:detail', args=[doctor.pk]))
		self.assertContains(response, 'Book this time')

	def test_doctor_profile_shows_booking_option_without_available_times(self):
		doctor = DoctorProfile.objects.get(user__username='jordan_lee')

		response = self.client.get(reverse('doctors:detail', args=[doctor.pk]))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'Book appointment')
		self.assertContains(response, 'has not listed any upcoming appointment times yet')
		self.assertContains(response, reverse('doctors:list'))

	def test_empty_directory_explains_doctor_approval(self):
		DoctorProfile.objects.update(is_approved=False)

		response = self.client.get(reverse('doctors:list'))

		self.assertContains(response, 'No doctors listed yet.')
		self.assertContains(response, 'Register as a clinician')

	def test_overlapping_availability_is_rejected(self):
		doctor = DoctorProfile.objects.get(user__username='jordan_lee')
		start_at = timezone.now() + timedelta(days=2)
		AvailableSlot.objects.create(doctor=doctor, start_at=start_at, end_at=start_at + timedelta(minutes=30))
		overlapping_slot = AvailableSlot(
			doctor=doctor,
			start_at=start_at + timedelta(minutes=15),
			end_at=start_at + timedelta(minutes=45),
		)

		with self.assertRaises(ValidationError):
			overlapping_slot.full_clean()

	def test_doctor_can_add_future_availability(self):
		doctor = DoctorProfile.objects.get(user__username='jordan_lee')
		self.client.force_login(doctor.user)
		start_at = timezone.localtime(timezone.now() + timedelta(days=3)).replace(second=0, microsecond=0)
		end_at = start_at + timedelta(minutes=30)

		response = self.client.post(reverse('doctors:slots'), {
			'start_at': start_at.strftime('%Y-%m-%dT%H:%M'),
			'end_at': end_at.strftime('%Y-%m-%dT%H:%M'),
		})

		self.assertRedirects(response, reverse('doctors:slots'))
		self.assertTrue(AvailableSlot.objects.filter(doctor=doctor, start_at=start_at).exists())

	def test_admin_can_add_doctor_from_separate_portal(self):
		admin = User.objects.create_superuser(
			username='clinic_admin',
			email='admin@example.com',
			password='LimeTree-Clinic-8246',
		)
		self.client.force_login(admin)

		response = self.client.post(reverse('admin_portal:add_doctor'), {
			'username': 'new_doctor',
			'first_name': 'Morgan',
			'last_name': 'Reed',
			'email': 'morgan@example.com',
			'specialization': Specialization.objects.get(name='Family Medicine').pk,
			'bio': 'Primary care.',
			'qualifications': 'MD',
			'years_experience': 4,
			'consultation_fee': '80.00',
			'clinic_address': '10 Main Street',
			'is_approved': 'on',
			'password1': 'LimeTree-Clinic-8246',
			'password2': 'LimeTree-Clinic-8246',
		})

		self.assertRedirects(response, reverse('admin_portal:dashboard'))
		doctor_user = User.objects.get(username='new_doctor')
		self.assertEqual(doctor_user.role, User.Role.DOCTOR)
		self.assertTrue(doctor_user.doctor_profile.is_approved)

		start_at = timezone.localtime(timezone.now() + timedelta(days=3)).replace(second=0, microsecond=0)
		end_at = start_at + timedelta(minutes=30)
		response = self.client.post(
			reverse('admin_portal:doctor_availability', args=[doctor_user.doctor_profile.pk]),
			{
				'start_at': start_at.strftime('%Y-%m-%dT%H:%M'),
				'end_at': end_at.strftime('%Y-%m-%dT%H:%M'),
			},
		)

		self.assertRedirects(
			response,
			reverse('admin_portal:doctor_availability', args=[doctor_user.doctor_profile.pk]),
		)
		self.assertTrue(doctor_user.doctor_profile.slots.filter(start_at=start_at).exists())
		self.client.logout()
		self.assertContains(
			self.client.get(reverse('doctors:detail', args=[doctor_user.doctor_profile.pk])),
			'Sign in to book',
		)
