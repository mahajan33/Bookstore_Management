from django import forms
from django.contrib.auth.models import User


class ProfileForm(forms.ModelForm):

    email = forms.EmailField(required=True)

    class Meta:
        model = User

        fields = [
            'first_name',
            'last_name',
            'email'
        ]

        widgets = {
            'first_name': forms.TextInput(
                attrs={'class': 'form-control'}
            ),
            'last_name': forms.TextInput(
                attrs={'class': 'form-control'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].widget.attrs.update({
            'class': 'form-control'
        })

from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django import forms


class RegisterForm(UserCreationForm):

    email = forms.EmailField(required=True)

    class Meta:
        model = User

        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'password1',
            'password2'
        ]

    def clean_email(self):

        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exists():

            raise forms.ValidationError(
                'This email is already registered.'
            )

        return email