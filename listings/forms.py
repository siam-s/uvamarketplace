from django import forms
from .models import Listing

from django import forms
from .models import Listing, ListingMedia

class ListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = ['title', 'description', 'price', 'category']

from django import forms
from .models import ListingMedia

class ListingMediaForm(forms.ModelForm):
    class Meta:
        model = ListingMedia
        fields = ['file', 'is_video']