from django.test import TestCase
from django.urls import reverse

from doctors.models import Specialization


class HomepageTests(TestCase):
	def test_homepage_renders_search_and_registration_links(self):
		response = self.client.get(reverse('core:home'))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'Good care begins with a')
		self.assertContains(response, 'home-doctor-search')
		self.assertContains(response, reverse('accounts:register_patient'))

	def test_homepage_specialties_link_to_the_matching_doctor_list(self):
		specialization, _ = Specialization.objects.get_or_create(name='Cardiology')

		response = self.client.get(reverse('core:home'))

		self.assertContains(response, specialization.name)
		self.assertContains(
			response,
			f'href="{reverse("doctors:list")}?specialization={specialization.pk}"',
		)
