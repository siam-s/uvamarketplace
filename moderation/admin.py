from django.contrib import admin
from .models import Ban, Mute, Report, ReportCategory

admin.site.register(Ban)
admin.site.register(Mute)
admin.site.register(Report)
admin.site.register(ReportCategory)

