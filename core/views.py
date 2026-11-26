from django.shortcuts import render

from doctors.models import Specialization


def home(request):
	return render(request, 'core/home.html', {
		'specializations': Specialization.objects.all(),
	})
