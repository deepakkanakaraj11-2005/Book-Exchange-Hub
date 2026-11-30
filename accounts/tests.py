import io
import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from accounts.models import ResidentProfile


def make_avatar(name='resident.png', fmt='PNG'):
    buf = io.BytesIO()
    img = Image.new('RGB', (48, 48), color=(31, 58, 46))
    img.save(buf, format=fmt)
    return SimpleUploadedFile(name, buf.getvalue(), content_type=f'image/{fmt.lower()}')


class ResidentAuthTests(TestCase):
    def setUp(self):
        self.media_dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.media_dir, ignore_errors=True)

    def test_signup_with_avatar_and_profile_update(self):
        with override_settings(MEDIA_ROOT=self.media_dir):
            resp = self.client.post(
                reverse('accounts:signup'),
                {
                    'username': 'rohit_h',
                    'first_name': 'Rohit',
                    'last_name': 'Verma',
                    'email': 'rohit@housing.edu',
                    'hostel_block': 'Block A, 108',
                    'avatar': make_avatar('rohit.jpg', 'JPEG'),
                    'password1': 'HubSecure99!',
                    'password2': 'HubSecure99!',
                },
            )
            self.assertRedirects(resp, reverse('books:catalog'))
            user = User.objects.get(username='rohit_h')
            self.assertEqual(user.resident_profile.hostel_block, 'Block A, 108')
            old_name = user.resident_profile.avatar.name
            self.assertTrue(bool(old_name))

            self.client.post(
                reverse('accounts:profile'),
                {
                    'first_name': 'Rohit',
                    'last_name': 'Verma',
                    'email': 'rohit@housing.edu',
                    'hostel_block': 'Block C, 305',
                    'avatar': make_avatar('new_rohit.webp', 'WEBP'),
                },
            )
            profile = ResidentProfile.objects.get(user=user)
            self.assertEqual(profile.hostel_block, 'Block C, 305')
            self.assertNotEqual(profile.avatar.name, old_name)

    def test_reject_invalid_avatar_extension_and_oversized_file(self):
        with override_settings(MEDIA_ROOT=self.media_dir):
            gif_avatar = make_avatar('bad.gif', 'GIF')
            resp = self.client.post(
                reverse('accounts:signup'),
                {
                    'username': 'gif_user',
                    'first_name': 'Gif',
                    'last_name': 'User',
                    'email': 'gif@housing.edu',
                    'hostel_block': 'Block B',
                    'avatar': gif_avatar,
                    'password1': 'HubSecure99!',
                    'password2': 'HubSecure99!',
                },
            )
            self.assertEqual(resp.status_code, 200)
            self.assertIn('avatar', resp.context['form'].errors)

            big_file = SimpleUploadedFile('big.png', b'0' * (2 * 1024 * 1024 + 100), content_type='image/png')
            resp_big = self.client.post(
                reverse('accounts:signup'),
                {
                    'username': 'big_user',
                    'first_name': 'Big',
                    'last_name': 'User',
                    'email': 'big@housing.edu',
                    'hostel_block': 'Block B',
                    'avatar': big_file,
                    'password1': 'HubSecure99!',
                    'password2': 'HubSecure99!',
                },
            )
            self.assertEqual(resp_big.status_code, 200)
            self.assertIn('avatar', resp_big.context['form'].errors)
