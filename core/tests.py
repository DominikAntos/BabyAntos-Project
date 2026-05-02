from django.test import TestCase
from django.contrib.auth.models import User
from .models import Baby
from datetime import date, timedelta

# Klasa testowa dziedziczy po TestCase, co zapewnia czystą bazę danych dla każdego testu.
class BabyModelTest(TestCase):
    
    # Metoda setUp jest wywoływana przed KAŻDYM testem w tej klasie.
    # Służy do przygotowania środowiska (Arrange).
    def setUp(self):
        # Tworzymy wirtualnego użytkownika i profil dziecka w tymczasowej bazie danych.
        self.user = User.objects.create_user(username='testtata', password='password123')
        self.baby = Baby.objects.create(
            user=self.user,
            name="Antosia",
            # Ustawiamy datę urodzenia na 5 dni temu.
            birth_date=date.today() - timedelta(days=5)
        )

    # Każda metoda testowa musi zaczynać się od słowa "test_".
    def test_baby_age_calculation(self):
        """Sprawdza, czy logika biznesowa wieku w dniach jest poprawnie liczony"""
        # Act: Pobieramy wartość wieku z modelu.
        calculated_age = self.baby.age_in_days
        
        # Assert: Sprawdzamy, czy wynik zgadza się z oczekiwaniami (5 dni).
        self.assertEqual(calculated_age, 5)

    def test_dashboard_access_logged_in(self):
        """Test integracyjny: Sprawdza uprawnienia i dostęp do strony głównej"""
        # Act: Symulujemy logowanie użytkownika przez wbudowanego klienta testowego.
        self.client.login(username='testtata', password='password123')
        
        # Wykonujemy żądanie GET na stronę główną ('/').
        response = self.client.get('/')
        
        # Assert: Sprawdzamy, czy serwer zwrócił kod 200 (OK).
        self.assertEqual(response.status_code, 200)