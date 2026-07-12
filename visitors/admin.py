from django.contrib import admin
from django.utils.html import format_html
from django.urls import path
from django.shortcuts import redirect
from django.utils import timezone
from .models import VisitorLog

@admin.register(VisitorLog)
class VisitorLogAdmin(admin.ModelAdmin):
    # Added 'v_actions' to the end of the list
    list_display = ('visitor_name', 'get_host', 'status', 'check_in', 'v_actions')
    list_filter = ('status', 'purpose')
    search_fields = ('visitor_name', 'student__user__name')

    def get_host(self, obj):
        return obj.student.user.name
    get_host.short_description = 'Host Student'

    # --- THE BUTTON GENERATOR ---
    def v_actions(self, obj):
        if obj.status == 'pending':
            return format_html(
                '<a class="btn btn-sm btn-success" href="{}">Approve</a> '
                '<a class="btn btn-sm btn-danger" href="{}">Reject</a>',
                f'./{obj.pk}/set-status/approved/',
                f'./{obj.pk}/set-status/rejected/'
            )
        elif obj.status == 'approved':
            return format_html(
                '<a class="btn btn-sm btn-warning" href="{}">Check Out</a>',
                f'./{obj.pk}/set-status/checked_out/'
            )
        return format_html('<span class="text-muted">Completed</span>')

    v_actions.short_description = 'Quick Actions'
    v_actions.allow_tags = True

    # --- THE BUTTON LOGIC ---
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                '<path:object_id>/set-status/<str:status>/',
                self.admin_site.admin_view(self.change_visitor_status),
                name='visitor-status-change',
            ),
        ]
        return custom_urls + urls

    def change_visitor_status(self, request, object_id, status):
        visitor = self.get_object(request, object_id)
        if visitor:
            visitor.status = status
            if status == 'approved':
                visitor.check_in = timezone.now()
            elif status == 'checked_out':
                visitor.check_out = timezone.now()
            visitor.save()
            
            self.message_user(request, f"Visitor {visitor.visitor_name} is now {status.replace('_', ' ')}.")
        return redirect('../../') # Go back to the list