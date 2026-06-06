import re

from django import forms


class PaymentForm(forms.Form):
    card_number = forms.CharField(
        label='رقم البطاقة',
        max_length=21,
        widget=forms.TextInput(attrs={
            'placeholder': '1234 5678 9012 3456',
            'autocomplete': 'off',
            'dir': 'ltr',
            'inputmode': 'numeric',
            'maxlength': '21',
        }),
    )
    expiry_date = forms.CharField(
        label='تاريخ الانتهاء',
        max_length=7,
        widget=forms.TextInput(attrs={
            'placeholder': 'MM/YY',
            'autocomplete': 'off',
            'dir': 'ltr',
        }),
    )
    cvv = forms.CharField(
        label='CVV',
        max_length=4,
        widget=forms.TextInput(attrs={
            'placeholder': '123',
            'autocomplete': 'off',
            'dir': 'ltr',
        }),
    )

    def clean_card_number(self):
        card_number = re.sub(r'\s+', '', self.cleaned_data['card_number'])
        if not card_number.isdigit() or len(card_number) < 13 or len(card_number) > 17:
            raise forms.ValidationError('أدخل رقم بطاقة صالح (13–17 رقم).')
        return card_number

    def clean_expiry_date(self):
        expiry_date = self.cleaned_data['expiry_date'].strip()
        if not re.fullmatch(r'\d{2}/\d{2}', expiry_date):
            raise forms.ValidationError('استخدم الصيغة MM/YY.')
        return expiry_date

    def clean_cvv(self):
        cvv = self.cleaned_data['cvv'].strip()
        if not cvv.isdigit() or len(cvv) not in (3, 4):
            raise forms.ValidationError('أدخل CVV صالح (3 أو 4 أرقام).')
        return cvv


class OTPForm(forms.Form):
    otp_code = forms.CharField(
        label='رمز OTP',
        max_length=6,
        min_length=6,
        widget=forms.TextInput(attrs={
            'placeholder': '123456',
            'autocomplete': 'off',
            'dir': 'ltr',
            'inputmode': 'numeric',
        }),
    )

    def clean_otp_code(self):
        otp_code = self.cleaned_data['otp_code'].strip()
        if not otp_code.isdigit():
            raise forms.ValidationError('رمز OTP يجب أن يكون أرقاماً فقط.')
        return otp_code
