from django.shortcuts import render
from django.template.loaders import render_to_string
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.utils.encoding import force_bytes
from .forms import ComputingIDForm

def get_computing_id(request):

    if request.method == 'POST':
        form = ComputingIDForm(request.POST)
        if form.is_valid():
            computing_id = form.cleaned_data['computing_id']
            # Process the computing ID as needed
    else:
        form = ComputingIDForm()

    return render(request, 'verification/computing_id.html', {'form': form})
