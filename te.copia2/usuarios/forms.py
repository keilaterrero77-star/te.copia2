from django import forms

class RespuestaForm(forms.Form):
    asunto = forms.CharField(
        label='Asunto',
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'vTextField'})
    )
    
    mensaje = forms.CharField(
        label='Respuesta',
        widget=forms.Textarea(attrs={'rows': 5, 'cols': 60, 'class': 'vLargeTextField'}),
        help_text='Escribe aquí tu respuesta al mensaje del contacto.'
    )
    
    incluir_original = forms.BooleanField(
        label='Incluir mensaje original',
        required=False,
        initial=True,
        help_text='Incluir el mensaje original en la respuesta.'
    )
