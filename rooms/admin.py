from django.contrib import admin
from .models import Room, Allocation # Assuming you have both

admin.site.register(Room)
admin.site.register(Allocation)