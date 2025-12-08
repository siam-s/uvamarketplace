from django import forms
from .models import Listing, ListingMedia, Category

class ListingForm(forms.ModelForm):
    categories = forms.ModelMultipleChoiceField(
        queryset=Category.objects.all().order_by('name'),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label='Categories'
    )
    
    class Meta:
        model = Listing
        fields = ['title', 'description', 'price', 'categories', 'condition', 'location']


class ListingMediaForm(forms.ModelForm):
    class Meta:
        model = ListingMedia
        fields = ['file']
        # Remove the widgets line entirely - we'll handle multiple files in the view