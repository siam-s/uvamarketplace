from django.shortcuts import redirect, render
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.utils.encoding import force_bytes, force_str
from .forms import ComputingIDForm
from django.contrib.sites.shortcuts import get_current_site
from .tokens import computingid_verification_token
from django.core.mail import EmailMessage
from django.contrib.auth import get_user_model
from django.contrib import messages

def activate(request):
    return render(request, 'verification/activate.html')

def get_computing_id(request):
    if request.method == 'POST':
        form = ComputingIDForm(request.POST)
        if form.is_valid():
            computing_id = form.cleaned_data['computing_id']
            # Process the computing ID as needed
            current_site = get_current_site(request)
            mail_subject = '[UVAMarketplace] UVA Student Verification'
            message = render_to_string('uva_verification_email.html', {
                'user': request.user,
                'domain': current_site.domain,
                'uid': urlsafe_base64_encode(force_bytes(request.user.pk)),
                'computing_id': computing_id,
                'token': computingid_verification_token.make_token(request.user),
            })
            to_email = str(form.cleaned_data.get('computing_id')) + '@virginia.edu'
            email = EmailMessage(mail_subject, message, to=[to_email])
            email.send()
            messages.success(request, 'Verification email sent to your UVA email address.')
            return redirect("profile_by_username", slug=request.user.username)
    else:
        form = ComputingIDForm()

    return render(request, 'activate.html', {'form': form})

def activate_computing_id(request, uidb64, token):
    User = get_user_model()
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    if user is not None and computingid_verification_token.check_token(user, token):
        user.profile.computing_id = request.GET.get('computing_id')
        user.profile.is_computing_id_verified = True
        user.profile.save()
        messages.success(request, 'Your computing ID has been successfully verified.')
        return redirect("profile_by_username", slug=user.username)
    else:
        messages.error(request, 'The verification link is invalid or has expired.')
        return redirect("get_computing_id")