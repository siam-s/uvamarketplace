from django.shortcuts import render, redirect
from django.http import HttpResponse

def index(request):
    #return render(request, 'index.html')
    return render(request, 'listings_list.html')
   
