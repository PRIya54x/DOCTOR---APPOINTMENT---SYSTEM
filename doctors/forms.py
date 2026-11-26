from django import forms
from django.contrib.auth.forms import UserCreationForm

from accounts.models import User

from .models import AvailableSlot, DoctorProfile, Specialization


class DoctorProfileForm(forms.ModelForm):
    class Meta:
        model = DoctorProfile
        fields = (
            'specialization',
            'bio',
            'qualifications',
            'years_experience',
            'consultation_fee',
            'clinic_address',
        )
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class AvailableSlotForm(forms.ModelForm):
    class Meta:
        model = AvailableSlot
        fields = ('start_at', 'end_at')
        widgets = {
            'start_at': forms.DateTimeInput(format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'end_at': forms.DateTimeInput(format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local', 'class': 'form-control'}),
        }

    def __init__(self, *args, doctor=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.doctor = doctor
        for field in ('start_at', 'end_at'):
            self.fields[field].input_formats = ['%Y-%m-%dT%H:%M']


class DoctorCreateForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')

    field_order = [
        'username', 'first_name', 'last_name', 'email',
        'specialization', 'bio', 'qualifications', 'years_experience',
        'consultation_fee', 'clinic_address', 'is_approved',
        'password1', 'password2',
    ]

    specialization = forms.ModelChoiceField(queryset=Specialization.objects.none())
    bio = forms.CharField(required=False, max_length=1600, widget=forms.Textarea(attrs={'rows': 4}))
    qualifications = forms.CharField(required=False, max_length=240)
    years_experience = forms.IntegerField(required=False, min_value=0, initial=0)
    consultation_fee = forms.DecimalField(required=False, max_digits=8, decimal_places=2, min_value=0, initial=0)
    clinic_address = forms.CharField(required=False, max_length=240)
    is_approved = forms.BooleanField(required=False, initial=True, label='Approve and publish to directory')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['specialization'].queryset = Specialization.objects.order_by('name')
        self.fields['first_name'].required = True
        self.fields['last_name'].required = True
        self.order_fields(self.field_order)
        for name, field in self.fields.items():
            css = 'form-check-input' if isinstance(field.widget, forms.CheckboxInput) else 'form-control'
            field.widget.attrs['class'] = css

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.DOCTOR
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
            DoctorProfile.objects.create(
                user=user,
                specialization=self.cleaned_data['specialization'],
                bio=self.cleaned_data.get('bio', ''),
                qualifications=self.cleaned_data.get('qualifications', ''),
                years_experience=self.cleaned_data.get('years_experience', 0),
                consultation_fee=self.cleaned_data.get('consultation_fee', 0),
                clinic_address=self.cleaned_data.get('clinic_address', ''),
                is_approved=self.cleaned_data.get('is_approved', False),
            )
        return user


