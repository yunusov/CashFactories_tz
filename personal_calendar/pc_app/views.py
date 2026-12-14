from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.views.generic import ListView
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView


@login_required
def index(request):
    return render(request, 'index.html')