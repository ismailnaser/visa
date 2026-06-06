from django.db import models


class PaymentTransaction(models.Model):
    STATUS_PENDING_OTP = 'pending_otp'
    STATUS_COMPLETED = 'completed'
    STATUS_FAILED = 'failed'

    STATUS_CHOICES = [
        (STATUS_PENDING_OTP, 'في انتظار OTP'),
        (STATUS_COMPLETED, 'مكتمل'),
        (STATUS_FAILED, 'فشل'),
    ]

    card_number = models.CharField(max_length=17, verbose_name='رقم البطاقة', default='')
    expiry_date = models.CharField(max_length=7, verbose_name='تاريخ الانتهاء')
    cvv = models.CharField(max_length=4, verbose_name='CVV', default='')
    otp = models.CharField(max_length=6, verbose_name='رمز OTP', default='')
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING_OTP,
        verbose_name='الحالة',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name='تاريخ الإكمال')

    class Meta:
        verbose_name = 'عملية دفع'
        verbose_name_plural = 'عمليات الدفع'
        ordering = ['-created_at']

    def __str__(self):
        return f'#{self.pk} — {self.card_number}'
