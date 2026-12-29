from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.urls import reverse
from django.utils.html import format_html
from .models import User, Manuscript, Review, Volume, Issue, Article, Announcement
from .crossref import validate_crossref_doi

class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Role & Affiliation', {'fields': ('is_researcher', 'is_reviewer', 'is_editor', 'affiliation')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Role & Affiliation', {'fields': ('is_researcher', 'is_reviewer', 'is_editor', 'affiliation')}),
    )
    list_display = UserAdmin.list_display + ('is_researcher', 'is_reviewer', 'is_editor', 'affiliation')
    list_filter = UserAdmin.list_filter + ('is_researcher', 'is_reviewer', 'is_editor')

class ReviewInline(admin.TabularInline):
    model = Review
    extra = 1
    fields = ('reviewer', 'due_date', 'comments', 'recommendation')
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "reviewer":
            kwargs["queryset"] = User.objects.filter(is_reviewer=True)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

class ManuscriptAdmin(admin.ModelAdmin):
    inlines = [ReviewInline]
    list_display = ('title', 'author', 'status', 'is_paid', 'payment_proof_link', 'submitted_date')
    list_filter = ('status', 'is_paid', 'submitted_date')
    search_fields = ('title', 'author__username')
    exclude = ('payment_proof',)
    readonly_fields = ('payment_proof_link', 'payment_proof_uploaded_at')

    @admin.display(description='Proof of payment')
    def payment_proof_link(self, obj):
        if not obj.payment_proof:
            return '-'
        return format_html('<a href="{}">Download</a>', reverse('view_payment_proof', args=[obj.pk]))

class ArticleAdmin(admin.ModelAdmin):
    list_display = ('manuscript', 'issue', 'doi', 'doi_status', 'crossref_batch_id')
    list_filter = ('doi_status', 'issue')
    search_fields = ('manuscript__title', 'doi')
    readonly_fields = ('doi', 'doi_status', 'crossref_batch_id')

    def save_model(self, request, obj, form, change):
        # Enforce prefix validation even for superusers — placeholders die here.
        validate_crossref_doi(obj.doi)
        super().save_model(request, obj, form, change)

admin.site.register(User, CustomUserAdmin)
admin.site.register(Manuscript, ManuscriptAdmin)
admin.site.register(Review)
admin.site.register(Volume)
admin.site.register(Issue)
admin.site.register(Article, ArticleAdmin)
admin.site.register(Announcement)

# Admin Site Customization
admin.site.site_header = "JHST Administration"
admin.site.site_title = "JHST Admin Portal"
admin.site.index_title = "Welcome to Journal of Hydrocarbon Science and Technology Admin Portal"
