import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth.models import User
from core.models import Baby, Feeding, Diaper, Inventory, Sleep, Weight
from faker import Faker

# Klasa Command pozwala na uruchomienie skryptu komendą: python manage.py seed_db
class Command(BaseCommand):
    help = 'Generuje kompletne dane testowe z poprawnymi trendami i pełnym magazynem'

    def handle(self, *args, **kwargs):
        # Inicjalizacja biblioteki Faker do generowania danych
        fake = Faker('pl_PL')
        self.stdout.write("Zasiedlanie bazy... Przywracanie pełnego magazynu i trendów.")

        # --- 1. UŻYTKOWNIK I PROFIL DZIECKA ---
        # get_or_create zapobiega dublowaniu się rekordów przy wielokrotnym uruchamianiu skryptu
        user, created = User.objects.get_or_create(username='test_tata')
        if created:
            user.set_password('projekt2026')  # Ustawienie bezpiecznego hasła w bazie
            user.save()

        # Tworzymy profil dziecka przypisany do powyższego użytkownika
        baby, _ = Baby.objects.get_or_create(
            user=user, 
            defaults={
                'name': 'Maja', 
                'birth_date': timezone.now().date() - timedelta(days=60) # Data urodzenia 60 dni temu
            }
        )

        # --- 2. GENEROWANIE DANYCH HISTORYCZNYCH (PĘTLA CZASOWA) ---
        start_weight = 3.25  # Waga wyjściowa w kg
        
        # reversed(range(30)) sprawia, że generujemy dane od 30 dni temu aż do dzisiaj.
        # i=29 oznacza "29 dni temu", i=0 oznacza "dzisiaj".
        for i in reversed(range(30)):
            # Obliczamy datę dla konkretnego kroku pętli
            target_date = timezone.now().date() - timedelta(days=i)
            # Konwertujemy datę na pełny format z czasem (datetime), ustawiając start na północ
            target_dt = timezone.make_aware(
                timezone.datetime.combine(target_date, timezone.datetime.min.time())
            )

            # --- KARMIENIA ---
            # Losujemy od 6 do 8 karmień na każdą dobę
            for _ in range(random.randint(6, 8)):
                # Losujemy konkretną godzinę i minutę karmienia w obrębie danej doby
                feeding_time = target_dt + timedelta(hours=random.randint(0, 23), minutes=random.randint(0, 59))
                
                f = Feeding.objects.create(
                    baby=baby,
                    start_time=feeding_time,
                    feeding_type=random.choice(['left_breast', 'right_breast', 'bottle']),
                    amount_ml=random.randint(90, 150) if random.random() > 0.5 else None
                )
                
                Feeding.objects.filter(pk=f.pk).update(start_time=feeding_time)

            # --- PIELUCHY ---
            for _ in range(random.randint(4, 7)):
                Diaper.objects.create(
                    baby=baby, 
                    time=target_dt + timedelta(hours=random.randint(0, 23)), 
                    status=random.choice(['wet', 'dirty', 'both'])
                )

            # --- SEN ---
            for _ in range(random.randint(2, 4)):
                s_start = target_dt + timedelta(hours=random.randint(0, 18))
                Sleep.objects.create(
                    baby=baby,
                    start_time=s_start,
                    end_time=s_start + timedelta(hours=random.randint(1, 4)) # Sen trwa 1-4h
                )

            # --- WAGA (TREND WZROSTOWY) ---
            # Zapisujemy wagę co 3 dni (i % 3 == 0), żeby wykres był czytelny (niezbyt gęsty)
            if i % 3 == 0:
                days_passed = 30 - i # Ile dni minęło od początku symulacji
                # Obliczamy wagę: start + 30g za każdy dzień (logiczny przyrost noworodka)
                weight_val = start_weight + (days_passed * 0.030)
                
                w = Weight.objects.create(
                    baby=baby, 
                    value=round(weight_val, 2), 
                    date=target_date
                )
                # Ponownie używamy update(), aby upewnić się, że baza zapisała starą datę
                Weight.objects.filter(pk=w.pk).update(date=target_date)

        # --- 3. MAGAZYN (ZAPASY) ---
        # Lista produktów: (Nazwa, aktualna ilość, próg alarmowy)
        stock_items = [
            ('Pieluchy rozm. 1', 12, 5),
            ('Chusteczki nawilżane', 4, 10), # Ilość < próg = wywoła czerwony alert w UI
            ('Sól fizjologiczna', 20, 5),
            ('Gaziki jałowe', 50, 10),
        ]
        
        for name, qty, threshold in stock_items:
            # Tworzymy rekordy w magazynie. Jeśli już istnieją, zostaną zaktualizowane o defaults
            Inventory.objects.get_or_create(
                item_name=name, 
                defaults={'quantity': qty, 'low_stock_threshold': threshold}
            )

        # Informacja w konsoli o sukcesie (kolor zielony dzięki style.SUCCESS)
        self.stdout.write(self.style.SUCCESS('Projekt gotowy do prezentacji! Wszystkie założenia spełnione.'))