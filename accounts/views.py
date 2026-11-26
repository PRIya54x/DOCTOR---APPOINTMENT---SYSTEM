from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods

from .forms import RegistrationForm
from .models import User


@require_http_methods(['GET', 'POST'])
def register_patient(request):
	return _register(request, User.Role.PATIENT, 'Patient')


@require_http_methods(['GET', 'POST'])
def register_doctor(request):
	return _register(request, User.Role.DOCTOR, 'Clinician')


def _register(request, role, role_label):
	next_url = request.POST.get('next') or request.GET.get('next', '')
	if request.method == 'POST':
		form = RegistrationForm(request.POST, user_role=role)
		if form.is_valid():
			user = form.save()
			login(request, user)
			messages.success(request, f'Your {role_label.lower()} account is ready.')
			if next_url and url_has_allowed_host_and_scheme(
				next_url,
				allowed_hosts={request.get_host()},
				require_https=request.is_secure(),
			):
				return redirect(next_url)
			return redirect('core:home')
	else:
		form = RegistrationForm(user_role=role)
	return render(request, 'accounts/register.html', {
		'form': form,
		'role_label': role_label,
		'next': next_url,
	})

