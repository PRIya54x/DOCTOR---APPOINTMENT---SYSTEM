from django.test import TestCase
from django.urls import reverse

from .models import User


class RegistrationTests(TestCase):
	def registration_data(self, username):
		return {
			'username': username,
			'first_name': 'Taylor',
			'last_name': 'Morgan',
			'email': f'{username}@example.com',
			'password1': 'LimeTree-Clinic-8246',
			'password2': 'LimeTree-Clinic-8246',
		}

	def test_patient_registration_hashes_password_and_signs_in(self):
		response = self.client.post(
			reverse('accounts:register_patient'),
			self.registration_data('patient_taylor'),
		)

		self.assertRedirects(response, reverse('core:home'))
		user = User.objects.get(username='patient_taylor')
		self.assertEqual(user.role, User.Role.PATIENT)
		self.assertNotEqual(user.password, 'LimeTree-Clinic-8246')
		self.assertTrue(user.check_password('LimeTree-Clinic-8246'))
		self.assertTrue(self.client.get(reverse('core:home')).context['user'].is_authenticated)

	def test_patient_registration_returns_to_safe_booking_url(self):
		booking_url = '/appointments/book/999/'
		login_response = self.client.get(reverse('accounts:login'), {'next': booking_url})

		self.assertContains(login_response, 'register/patient/?next=')
		self.assertContains(login_response, booking_url)

		response = self.client.post(
			reverse('accounts:register_patient'),
			{**self.registration_data('patient_booking'), 'next': booking_url},
		)

		self.assertRedirects(response, booking_url, fetch_redirect_response=False)
		self.assertTrue(self.client.session.get('_auth_user_id'))

	def test_patient_registration_rejects_external_next_url(self):
		response = self.client.post(
			reverse('accounts:register_patient'),
			{**self.registration_data('patient_external'), 'next': 'https://example.com/'},
		)

		self.assertRedirects(response, reverse('core:home'))

	def test_doctor_registration_assigns_doctor_role(self):
		self.client.post(
			reverse('accounts:register_doctor'),
			self.registration_data('doctor_taylor'),
		)

		self.assertEqual(User.objects.get(username='doctor_taylor').role, User.Role.DOCTOR)

	def test_admin_portal_is_directly_accessible(self):
		response = self.client.get(reverse('admin_portal:dashboard'))

		self.assertEqual(response.status_code, 200)

	def test_admin_signup_route_does_not_offer_public_registration(self):
		response = self.client.get('/admin/signup/', follow=True)

		self.assertEqual(response.status_code, 200)
		self.assertNotContains(response, 'Create admin account')
		self.assertFalse(User.objects.exists())
