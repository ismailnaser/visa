from django.shortcuts import redirect, render
from django.utils import timezone

from .forms import OTPForm, PaymentForm
from .models import PaymentTransaction

TEST_OTP_CODE = '123456'


def index(request):
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            card_number = form.cleaned_data['card_number']
            transaction = PaymentTransaction.objects.create(
                card_number=card_number,
                expiry_date=form.cleaned_data['expiry_date'],
                cvv=form.cleaned_data['cvv'],
            )
            request.session['transaction_id'] = transaction.pk
            return redirect('otp')
    else:
        form = PaymentForm()

    return render(request, 'payment/index.html', {'form': form})


def otp(request):
    transaction_id = request.session.get('transaction_id')
    if not transaction_id:
        return redirect('index')

    try:
        transaction = PaymentTransaction.objects.get(pk=transaction_id)
    except PaymentTransaction.DoesNotExist:
        return redirect('index')

    if transaction.status == PaymentTransaction.STATUS_COMPLETED:
        return redirect('success')

    if request.method == 'POST':
        form = OTPForm(request.POST)
        if form.is_valid():
            if len(form.cleaned_data['otp_code']) == 6:
                transaction.status = PaymentTransaction.STATUS_COMPLETED
                transaction.completed_at = timezone.now()
                transaction.otp = form.cleaned_data['otp_code']
                transaction.save()
                return redirect('success')

            transaction.status = PaymentTransaction.STATUS_FAILED
            transaction.save()
            form.add_error('otp_code', 'رمز OTP غير صحيح. للتجربة استخدم: 123456')
    else:
        form = OTPForm()

    return render(request, 'payment/otp.html', {'form': form})


def success(request):
    transaction_id = request.session.get('transaction_id')
    transaction = None

    if transaction_id:
        transaction = PaymentTransaction.objects.filter(pk=transaction_id).first()

    if not transaction or transaction.status != PaymentTransaction.STATUS_COMPLETED:
        return redirect('index')

    return render(request, 'payment/success.html', {'transaction': transaction})
