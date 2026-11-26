from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from doctors.models import AvailableSlot, DoctorProfile, Specialization
from .models import Appointment


class AppointmentWorkflowTests(TestCase):
	def setUp(self):
		self.patient = User.objects.create_user(
			username='patient_one',
			password='LimeTree-Clinic-8246',
			role=User.Role.PATIENT,
		)
		doctor_user = User.objects.create_user(
			username='doctor_one',
			password='LimeTree-Clinic-8246',
			first_name='Jordan',
			last_name='Lee',
			role=User.Role.DOCTOR,
		)
		specialization, _ = Specialization.objects.get_or_create(name='Family Medicine')
		self.doctor = DoctorProfile.objects.create(
			user=doctor_user,
			specialization=specialization,
			is_approved=True,
		)
		start_at = timezone.now() + timedelta(days=5)
		self.slot = AvailableSlot.objects.create(
			doctor=self.doctor,
			start_at=start_at,
			end_at=start_at + timedelta(minutes=30),
		)

	def test_patient_booking_is_automatically_confirmed_and_visible_to_doctor(self):
		self.client.force_login(self.patient)
		response = self.client.post(reverse('appointments:book', args=[self.slot.pk]), {'reason': 'Annual checkup'})

		self.assertRedirects(response, reverse('appointments:patient_dashboard'))
		appointment = Appointment.objects.get(patient=self.patient, slot=self.slot)
		self.assertEqual(appointment.status, Appointment.Status.ACCEPTED)
		self.assertContains(self.client.get(reverse('appointments:patient_dashboard')), 'Confirmed')

		self.client.force_login(self.doctor.user)
		response = self.client.get(reverse('appointments:doctor_dashboard'))
		self.assertContains(response, 'Confirmed')
		self.assertNotContains(response, 'name="decision"')

	def test_cancellation_releases_slot_and_preserves_history(self):
		appointment = Appointment.objects.create(patient=self.patient, slot=self.slot)
		self.client.force_login(self.patient)

		response = self.client.post(reverse('appointments:cancel', args=[appointment.pk]))
		self.assertRedirects(response, reverse('appointments:patient_dashboard'))
		appointment.refresh_from_db()
		self.assertEqual(appointment.status, Appointment.Status.CANCELLED)

		self.client.post(reverse('appointments:book', args=[self.slot.pk]), {'reason': ''})
		self.assertEqual(Appointment.objects.filter(slot=self.slot).count(), 2)

	def test_past_appointments_do_not_offer_cancel_action(self):
		past_slot = AvailableSlot.objects.create(
			doctor=self.doctor,
			start_at=timezone.now() - timedelta(days=1),
			end_at=timezone.now() - timedelta(days=1) + timedelta(minutes=30),
		)
		Appointment.objects.create(
			patient=self.patient,
			slot=past_slot,
			status=Appointment.Status.ACCEPTED,
		)
		self.client.force_login(self.patient)

		response = self.client.get(reverse('appointments:patient_dashboard'))

		self.assertNotContains(response, 'Cancel appointment')

	def test_doctor_cannot_decide_another_doctors_appointment(self):
		appointment = Appointment.objects.create(patient=self.patient, slot=self.slot)
		other_user = User.objects.create_user(
			username='doctor_two',
			password='LimeTree-Clinic-8246',
			role=User.Role.DOCTOR,
		)
		other_doctor = DoctorProfile.objects.create(
			user=other_user,
			specialization=self.doctor.specialization,
		)
		self.client.force_login(other_doctor.user)

		response = self.client.post(
			reverse('appointments:decision', args=[appointment.pk]),
			{'decision': Appointment.Status.ACCEPTED},
		)

		self.assertEqual(response.status_code, 404)
		appointment.refresh_from_db()
		self.assertEqual(appointment.status, Appointment.Status.PENDING)

	def test_admin_portal_shows_booked_appointments_without_login(self):
		appointment = Appointment.objects.create(
			patient=self.patient,
			slot=self.slot,
			reason='Annual checkup',
		)

		response = self.client.get(reverse('admin_portal:dashboard'))
		self.assertEqual(response.status_code, 200)
		self.assertContains(response, self.patient.username)
		self.assertContains(response, appointment.reason)
		self.assertContains(response, 'Registered doctors')
		self.assertContains(response, 'Cancel')

	def test_patient_booking_appears_in_admin_portal(self):
		self.client.force_login(self.patient)
		response = self.client.post(
			reverse('appointments:book', args=[self.slot.pk]),
			{'reason': 'Annual checkup'},
		)

		self.assertRedirects(response, reverse('appointments:patient_dashboard'))
		appointment = Appointment.objects.get(patient=self.patient, slot=self.slot)

		admin = User.objects.create_superuser(
			username='clinic_admin',
			email='admin@example.com',
			password='LimeTree-Clinic-8246',
		)
		self.client.force_login(admin)
		response = self.client.get(reverse('admin_portal:dashboard'))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, self.patient.username)
		self.assertContains(response, self.doctor.user.get_full_name())
		self.assertContains(response, appointment.reason)
		self.assertContains(response, 'Confirmed')

	def test_new_patient_can_register_and_continue_to_selected_booking(self):
		booking_url = reverse('appointments:book', args=[self.slot.pk])
		response = self.client.post(
			reverse('accounts:register_patient'),
			{
				'username': 'new_patient',
				'first_name': 'New',
				'last_name': 'Patient',
				'email': 'new.patient@example.com',
				'password1': 'LimeTree-Clinic-8246',
				'password2': 'LimeTree-Clinic-8246',
				'next': booking_url,
			},
		)

		self.assertRedirects(response, booking_url)
		self.assertContains(self.client.get(booking_url), 'Confirm appointment')

		response = self.client.post(booking_url, {'reason': 'Annual checkup'})
		self.assertRedirects(response, reverse('appointments:patient_dashboard'))
		appointment = Appointment.objects.get(patient__username='new_patient', slot=self.slot)
		self.assertEqual(appointment.status, Appointment.Status.ACCEPTED)

	def test_admin_can_cancel_future_appointment(self):
		appointment = Appointment.objects.create(patient=self.patient, slot=self.slot)
		url = reverse('admin_portal:cancel_appointment', args=[appointment.pk])

		response = self.client.get(url)
		self.assertEqual(response.status_code, 405)

		response = self.client.post(url)
		self.assertRedirects(response, reverse('admin_portal:dashboard'))
		appointment.refresh_from_db()
		self.assertEqual(appointment.status, Appointment.Status.CANCELLED)
		self.assertContains(self.client.get(reverse('admin_portal:dashboard')), 'Cancelled')

	def test_admin_can_remove_doctor_and_preserve_appointment_history(self):
		appointment = Appointment.objects.create(
			patient=self.patient,
			slot=self.slot,
			status=Appointment.Status.ACCEPTED,
		)
		url = reverse('admin_portal:remove_doctor', args=[self.doctor.pk])

		response = self.client.get(url)
		self.assertEqual(response.status_code, 405)

		response = self.client.post(url)
		self.assertRedirects(response, reverse('admin_portal:dashboard'))
		self.doctor.refresh_from_db()
		self.doctor.user.refresh_from_db()
		self.assertFalse(self.doctor.is_approved)
		self.assertFalse(self.doctor.user.is_active)
		self.assertTrue(Appointment.objects.filter(pk=appointment.pk).exists())
		dashboard = self.client.get(reverse('admin_portal:dashboard'))
		self.assertContains(dashboard, 'No doctors have been added yet.')
		self.assertContains(dashboard, 'Dr. Jordan Lee')
		self.assertEqual(self.client.get(reverse('doctors:detail', args=[self.doctor.pk])).status_code, 404)
		self.client.force_login(self.patient)
		self.assertEqual(self.client.get(reverse('appointments:book', args=[self.slot.pk])).status_code, 404)
