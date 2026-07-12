import datetime
from django.contrib import admin
from django import forms
from django.forms import SelectDateWidget  # <--- Added this crucial import
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, StudentProfile, AdminAccount, StudentAccount

# 1. Custom Creation Form
class StudentCreationForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("email", "name", "role")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_unusable_password() 
        if commit:
            user.save()
        return user

# 2. Hostel Details Inline
class StudentProfileInline(admin.StackedInline):
    model = StudentProfile
    can_delete = False
    verbose_name = "Hostel & Academic Details"
    
    # 1. Improved CSS Fix: Force all inputs to be full-width and clean
    def formfield_for_dbfield(self, db_field, request, **kwargs):
        field = super().formfield_for_dbfield(db_field, request, **kwargs)
        # Apply to Course, Block, and other inputs that look squished
        if db_field.name in ['course', 'hostel_block', 'phone', 'guardian_phone', 'guardian_name']:
            field.widget.attrs.update({
                'style': 'width: 100%; min-width: 100%; box-sizing: border-box;',
                'class': 'form-control' # Uses Bootstrap class for better Jazzmin styling
            })
        return field

    def get_formset(self, request, obj=None, **kwargs):
        formset = super().get_formset(request, obj, **kwargs)
        this_year = datetime.date.today().year
        formset.form.base_fields['admission_date'].widget = SelectDateWidget(
            years=range(this_year - 10, this_year + 5)
        )
        return formset

    # 2. Optimized Layout: One field per row for clean vertical alignment
    # Removing the tuples (parentheses) forces them to stack vertically
    fields = (
        'student_id',
        'roll_number',
        'course',
        'phone',
        'hostel_block',
        'room_number',
        'guardian_name',
        'guardian_phone',
        'admission_date',
    )
    readonly_fields = ('student_id', 'roll_number')
    extra = 1

# 3. THE STUDENT PANEL
@admin.register(StudentAccount)
class StudentPanelAdmin(BaseUserAdmin):
    add_form = StudentCreationForm # Uses our custom "no-password" form
    list_display = ('get_id', 'name', 'email', 'get_roll', 'get_room', 'is_active')
    list_filter = ('student_data__hostel_block', 'is_active')
    inlines = (StudentProfileInline,)
    ordering = ('email',)
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'name', 'role'),
            'description': "ID, Roll No, and Password (Name@ID) will generate automatically on save."
        }),
    )

    fieldsets = (
        ("Account", {'fields': ('email', 'password')}),
        ("Identity", {'fields': ('name', 'role')}),
        ("Status", {'fields': ('is_active', 'is_staff')}),
    )

    # Functions to show profile data in the main table
    def get_id(self, obj): return obj.student_data.student_id if hasattr(obj, 'student_data') else "-"
    get_id.short_description = 'Student ID'

    def get_roll(self, obj): return obj.student_data.roll_number if hasattr(obj, 'student_data') else "-"
    get_roll.short_description = 'Roll No'

    def get_room(self, obj):
        if hasattr(obj, 'student_data'):
            return f"{obj.student_data.hostel_block}-{obj.student_data.room_number}"
        return "-"
    get_room.short_description = 'Room'

    def get_queryset(self, request):
        return super().get_queryset(request).filter(role='student')

# 4. THE ADMIN PANEL
@admin.register(AdminAccount)
class AdminPanelAdmin(BaseUserAdmin):
    list_display = ('email', 'name', 'is_staff', 'is_superuser')
    ordering = ('email',)
    
    # Standard Admin creation needs a password
    add_fieldsets = (
        (None, {'fields': ('email', 'name', 'password', 'is_staff', 'is_superuser')}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).filter(is_staff=True)

# Register Profile separately just in case
@admin.register(StudentProfile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'user', 'course', 'roll_number', 'room_number')
    readonly_fields = ('student_id', 'roll_number')