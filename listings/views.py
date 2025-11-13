from django.shortcuts import render, get_object_or_404
from django.views import View
from .models import Listing

class ListingListView(View):
    def get(self, request):
        listings = Listing.objects.all().order_by('-created_at')
        return render(request, 'listings/listing_list.html', {'listings': listings})


class ListingDetailView(View):
    def get(self, request, pk):
        listing = get_object_or_404(Listing, pk=pk)
        return render(request, 'listings/listing_detail.html', {'listing': listing})
