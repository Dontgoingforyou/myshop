from django import forms


class CouponApplyForm(forms.Form):
    code = forms.CharField(
        label='Купон',
        widget=forms.TextInput(attrs={'class': 'coupon-code', 'placeholder': 'Код купона'}),
    )