from django import forms
from .models import Feeding, Diaper, Sleep, Weight

# Formularze typu ModelForm automatycznie mapują pola z modelu na pola formularza HTML.

class FeedingForm(forms.ModelForm):
    class Meta:
        model = Feeding
        # Definiujemy tylko te pola, które rodzic ma wypełnić (np. baby i start_time 
        # są ustawiane automatycznie w widoku, więc ich tu nie ma).
        fields = ['feeding_type', 'amount_ml', 'notes']
        
        # Słownik widgets pozwala na "wstrzyknięcie" klas CSS do czystego HTML Django.
        # Dzięki temu formularz od razu wygląda nowocześnie (Bootstrap).
        widgets = {
            'feeding_type': forms.Select(attrs={'class': 'form-select form-control-lg'}),
            'amount_ml': forms.NumberInput(attrs={'class': 'form-control form-control-lg', 'placeholder': 'ml'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

class DiaperForm(forms.ModelForm):
    class Meta:
        model = Diaper
        fields = ['status']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select form-control-lg'}),
        }

class SleepForm(forms.ModelForm):
    class Meta:
        model = Sleep
        fields = ['start_time', 'end_time']
        widgets = {
            # Używamy typu 'datetime-local', aby przeglądarka wyświetliła wygodny kalendarz z zegarem.
            'start_time': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'end_time': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        }

    # --- WALIDACJA LOGICZNA  ---
    def clean(self):
        # Pobieramy oczyszczone dane (sprawdzone pod kątem typów danych)
        cleaned_data = super().clean()
        start_time = cleaned_data.get("start_time")
        end_time = cleaned_data.get("end_time")

        # Sprawdzamy logikę biznesową: Dziecko nie może obudzić się zanim zasnęło.
        if start_time and end_time:
            if end_time < start_time:
                # Jeśli wystąpi błąd, formularz nie zostanie zapisany, a użytkownik zobaczy komunikat.
                raise forms.ValidationError("Koniec snu nie może być wcześniej niż jego początek!")
        return cleaned_data

class WeightForm(forms.ModelForm):
    class Meta:
        model = Weight
        fields = ['value']
        widgets = {
            # 'step': '0.01' pozwala na wpisywanie wagi z dokładnością do gramów (np. 3.45 kg).
            'value': forms.NumberInput(attrs={'class': 'form-control form-control-lg', 'step': '0.01', 'placeholder': 'Waga w kg'}),
        }