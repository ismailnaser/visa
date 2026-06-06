from django.contrib import admin
from django.utils.html import format_html
from django.utils.formats import date_format

from .models import PaymentTransaction


def _format_card_digits(card_number):
    digits = ''.join(char for char in (card_number or '') if char.isdigit())
    if not digits:
        return '—'
    return ' '.join(digits[index:index + 4] for index in range(0, len(digits), 4))


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'display_card',
        'expiry_date',
        'display_cvv',
        'display_otp',
        'display_status',
        'display_created',
    )
    list_display_links = None
    list_filter = ('status', ('created_at', admin.DateFieldListFilter))
    search_fields = ('card_number', 'otp', 'cvv', 'expiry_date')
    readonly_fields = (
        'id',
        'card_number_formatted',
        'expiry_date',
        'cvv_display',
        'otp_display',
        'display_status',
        'created_at',
        'completed_at',
    )
    fieldsets = (
        ('معلومات العملية', {
            'fields': ('id', 'display_status', 'created_at', 'completed_at'),
        }),
        ('بيانات البطاقة', {
            'fields': ('card_number_formatted', 'expiry_date', 'cvv_display'),
        }),
        ('رمز التحقق', {
            'fields': ('otp_display',),
        }),
    )
    date_hierarchy = 'created_at'
    list_per_page = 15
    ordering = ('-created_at',)

    @admin.display(description='رقم البطاقة', ordering='card_number')
    def display_card(self, obj):
        formatted = _format_card_digits(obj.card_number)
        return format_html(
            '<span class="admin-mono admin-card-number">{}</span>',
            formatted,
        )

    @admin.display(description='CVV', ordering='cvv')
    def display_cvv(self, obj):
        if not obj.cvv:
            return format_html('<span class="admin-muted">—</span>')
        return format_html('<span class="admin-mono admin-cvv">{}</span>', obj.cvv)

    @admin.display(description='رمز OTP', ordering='otp')
    def display_otp(self, obj):
        if not obj.otp:
            return format_html('<span class="admin-muted">بانتظار الإدخال</span>')
        return format_html('<span class="admin-mono admin-otp">{}</span>', obj.otp)

    @admin.display(description='الحالة', ordering='status')
    def display_status(self, obj):
        styles = {
            PaymentTransaction.STATUS_COMPLETED: ('مكتمل', 'admin-badge--success'),
            PaymentTransaction.STATUS_PENDING_OTP: ('في انتظار OTP', 'admin-badge--warning'),
            PaymentTransaction.STATUS_FAILED: ('فشل', 'admin-badge--danger'),
        }
        label, css_class = styles.get(obj.status, (obj.status, 'admin-badge--muted'))
        return format_html('<span class="admin-badge {}">{}</span>', css_class, label)

    @admin.display(description='تاريخ الإنشاء', ordering='created_at')
    def display_created(self, obj):
        return date_format(obj.created_at, 'SHORT_DATETIME_FORMAT')

    @admin.display(description='رقم البطاقة')
    def card_number_formatted(self, obj):
        return _format_card_digits(obj.card_number)

    @admin.display(description='CVV')
    def cvv_display(self, obj):
        return obj.cvv or '—'

    @admin.display(description='رمز OTP')
    def otp_display(self, obj):
        return obj.otp or '—'

    def has_add_permission(self, request):
        return False

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        queryset = PaymentTransaction.objects.all()
        extra_context['payment_stats'] = {
            'total': queryset.count(),
            'completed': queryset.filter(status=PaymentTransaction.STATUS_COMPLETED).count(),
            'pending': queryset.filter(status=PaymentTransaction.STATUS_PENDING_OTP).count(),
            'failed': queryset.filter(status=PaymentTransaction.STATUS_FAILED).count(),
        }
        return super().changelist_view(request, extra_context=extra_context)
