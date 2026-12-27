from django.contrib import admin

from .models import Application, Interview, Notification, PlacementRecord

admin.site.register(Application)
admin.site.register(Interview)
admin.site.register(Notification)
admin.site.register(PlacementRecord)
