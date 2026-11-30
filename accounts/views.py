from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import ResidentProfileForm, ResidentSignupForm, ResidentUserForm
from .models import ResidentProfile


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('books:catalog')

    if request.method == 'POST':
        form = ResidentSignupForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome to the Community Book Exchange Hub.')
            return redirect('books:catalog')
    else:
        form = ResidentSignupForm()

    return render(request, 'accounts/signup.html', {'form': form})


@login_required
def profile_view(request):
    profile, _ = ResidentProfile.objects.get_or_create(user=request.user)
    old_avatar_name = profile.avatar.name if profile.avatar else None

    if request.method == 'POST':
        user_form = ResidentUserForm(request.POST, instance=request.user)
        profile_form = ResidentProfileForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            updated = profile_form.save(commit=False)
            new_upload = 'avatar' in request.FILES

            if profile_form.cleaned_data.get('remove_avatar') and not new_upload:
                if updated.avatar:
                    updated.avatar.delete(save=False)
                updated.avatar = None
            elif new_upload and old_avatar_name and old_avatar_name != updated.avatar.name:
                storage = updated.avatar.storage
                if storage.exists(old_avatar_name):
                    storage.delete(old_avatar_name)

            updated.save()
            messages.success(request, 'Profile and avatar updated.')
            return redirect('accounts:profile')
    else:
        user_form = ResidentUserForm(instance=request.user)
        profile_form = ResidentProfileForm(instance=profile)

    return render(
        request,
        'accounts/profile.html',
        {'user_form': user_form, 'profile_form': profile_form, 'profile': profile},
    )
