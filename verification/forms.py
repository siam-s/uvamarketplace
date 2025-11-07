from django import forms

class ComputingIDForm(forms.Form):
    computing_id = forms.CharField(label='Computing ID', max_length=10, required=True)
