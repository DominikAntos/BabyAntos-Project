from django.db import models
from django.contrib.auth.models import User
from datetime import date

# --- 1. MODEL DZIECKA (Główny profil) ---

class Baby(models.Model):
    # OneToOneField: Każdy użytkownik (tata/mama) ma dokładnie jeden profil dziecka.
    # CASCADE: Usunięcie konta użytkownika usuwa też dane dziecka.
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='baby_profile')
    name = models.CharField(max_length=100)
    birth_date = models.DateField(null=True, blank=True) 
    photo = models.ImageField(upload_to='baby_photos/', null=True, blank=True)

    # @property pozwala wywołać metodę tak, jakby była zwykłym polem (np. baby.age_in_days).
    # To doskonały przykład dynamicznego obliczania danych zamiast ich zbędnego składowania.
    @property
    def age_in_days(self):
        if self.birth_date and self.birth_date <= date.today():
            return (date.today() - self.birth_date).days
        return 0 

    def __str__(self):
        return self.name

# --- 2. LOGOWANIE ZDARZEŃ (Karmienie, Pieluchy, Sen) ---

class Feeding(models.Model):
    # Wybory (Choices) ograniczają zestaw opcji, co zapobiega błędom w bazie danych.
    FEEDING_CHOICES = [
        ('left_breast', 'Lewa Pierś'),
        ('right_breast', 'Prawa Pierś'),
        ('breast_both', 'Obie Piersi'),
        ('bottle', 'Butelka'),
    ]
    # ForeignKey: Jedno dziecko może mieć wiele wpisów o karmieniu (relacja jeden-do-wielu).
    baby = models.ForeignKey(Baby, on_delete=models.CASCADE, related_name='feedings')
    start_time = models.DateTimeField(auto_now_add=True)
    feeding_type = models.CharField(max_length=20, choices=FEEDING_CHOICES)
    amount_ml = models.PositiveIntegerField(null=True, blank=True, help_text="Wypełnij tylko dla butelki")
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        # get_feeding_type_display() to magiczna metoda Django, która zwraca ludzką nazwę z FEEDING_CHOICES.
        return f"Karmienie {self.get_feeding_type_display()} - {self.start_time.strftime('%H:%M')}"

class Diaper(models.Model):
    DIAPER_CHOICES = [
        ('wet', 'Tylko Siku 💧'),
        ('dirty', 'Kupka 💩'),
        ('both', 'Komplet ☢️'),
    ]
    baby = models.ForeignKey(Baby, on_delete=models.CASCADE, related_name='diapers')
    time = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=DIAPER_CHOICES)
    
    def __str__(self):
        return f"Pielucha ({self.get_status_display()}) - {self.time.strftime('%H:%M')}"

class Sleep(models.Model):
    baby = models.ForeignKey(Baby, on_delete=models.CASCADE)
    start_time = models.DateTimeField(verbose_name="Początek snu")
    end_time = models.DateTimeField(verbose_name="Koniec snu", null=True, blank=True)

    # Metoda obliczająca czas trwania snu w godzinach.
    def duration(self):
        if self.end_time:
            diff = self.end_time - self.start_time
            # total_seconds() / 3600 daje wynik w godzinach (np. 1.5h dla 90 minut).
            return diff.total_seconds() / 3600 
        return 0

# --- 3. POMIARY I LOGISTYKA ---

class Weight(models.Model):
    baby = models.ForeignKey(Baby, on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)
    # DecimalField jest lepsze dla wagi niż FloatField, bo unikamy błędów zaokrągleń binarnych.
    value = models.DecimalField(max_digits=5, decimal_places=2, verbose_name="Waga (kg)")
    
class Inventory(models.Model):
    item_name = models.CharField(max_length=100, help_text="np. Pieluchy rozm. 1, Chusteczki")
    quantity = models.PositiveIntegerField(default=0)
    low_stock_threshold = models.PositiveIntegerField(default=10, help_text="Przy jakiej ilości wszcząć alarm?")

    # Logika biznesowa sprawdzająca braki w magazynie.
    def is_low_stock(self):
        return self.quantity <= self.low_stock_threshold

    def __str__(self):
        return f"{self.item_name} (Stan: {self.quantity})"

# --- 4. FUNKCJE AI / GENERATYWNE ---
    
class Lullaby(models.Model):
    baby = models.ForeignKey(Baby, on_delete=models.CASCADE)
    keywords = models.CharField(max_length=200) # Słowa klucze podane AI
    content = models.TextField() # Treść kołysanki wygenerowana przez AI
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Kołysanka o {self.keywords} - {self.created_at.strftime('%d.%m')}"