from django.shortcuts import render
from django.http import HttpResponse
from store.models import *

def say_hello(request):
    query_set=(Product.objects.filter(id__in=OrderItem.objects.values('product__id')).distinct()).order_by('title')
    

    return render(request,"hello.html",{"name":"Mosh","products":query_set})

