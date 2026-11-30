from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import ResidentProfile
from .validators import validate_avatar_image


class ResidentSignupForm(UserCreationForm):
    first_name = forms.CharField(max_length=60, required=True)
    last_name = forms.CharField(max_length=60, required=True)
    email = forms.EmailField(required=True)
    hostel_block = forms.CharField(
        max_length=60,
        required=True,
        initial='Block C',
        help_text='Housing block / room reference for book handoffs.',
    )
    avatar = forms.ImageField(
        required=False,
        validators=[validate_avatar_image],
        help_text='Optional. JPG, PNG, or WEBP (max 2 MB).',
    )

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'hostel_block', 'avatar', 'password1', 'password2')

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name'].strip()
        user.last_name = self.cleaned_data['last_name'].strip()
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            profile, _ = ResidentProfile.objects.get_or_create(user=user)
            profile.hostel_block = self.cleaned_data['hostel_block'].strip()
            avatar = self.cleaned_data.get('avatar')
            if avatar:
                profile.avatar = avatar
            profile.save()
        return user


class ResidentLoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'autofocus': True, 'placeholder': 'Username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Password'})
    )


class ResidentUserForm(forms.ModelForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('That email is already linked to another resident.')
        return email


class ResidentProfileForm(forms.ModelForm):
    remove_avatar = forms.BooleanField(required=False, label='Remove current avatar')

    class Meta:
        model = ResidentProfile
        fields = ('hostel_block', 'avatar')
        widgets = {
            'avatar': forms.FileInput(attrs={'accept': '.jpg,.jpeg,.png,.webp'}),
        }

    def clean_avatar(self):
        avatar = self.cleaned_data.get('avatar')
        if avatar and hasattr(avatar, 'size'):
            validate_avatar_image(avatar)
        return avatar
