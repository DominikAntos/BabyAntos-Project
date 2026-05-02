from django.contrib import admin
from .models import Baby, Feeding, Diaper, Inventory

# --- 1. INLINES (Relacje wewnątrz jednego widoku) ---
# Inlines pozwalają edytować obiekty powiązane (np. karmienia) bezpośrednio 
# na stronie obiektu nadrzędnego (dziecka). To znacznie przyspiesza pracę.

class FeedingInline(admin.TabularInline):
    model = Feeding
    # extra = 1: Wyświetla jeden dodatkowy pusty wiersz, gotowy do wpisania nowego karmienia
    extra = 1 

class DiaperInline(admin.TabularInline):
    model = Diaper
    extra = 1

# --- 2. KONFIGURACJA MODELU DZIECKA ---

@admin.register(Baby)
class BabyAdmin(admin.ModelAdmin):
    # list_display: Definiuje kolumny widoczne na liście wszystkich dzieci
    list_display = ('name', 'birth_date', 'age_display')
    
    # inlines: Podpinamy zdefiniowane wyżej klasy, aby karmienia i pieluchy 
    # wyświetlały się pod danymi dziecka.
    inlines = [FeedingInline, DiaperInline]

    # Własna metoda wyświetlania (Custom Method):
    # Pozwala obliczać dane w locie i wyświetlać je jako kolumnę.
    def age_display(self, obj):
        # Korzystamy z właściwości (property) age_in_days zdefiniowanej w models.py
        return f"{obj.age_in_days} dni"
    
    # Ustawia nagłówek kolumny w panelu admina
    age_display.short_description = "Wiek dziecka"

# --- 3. KONFIGURACJA ZDARZEŃ (Karmienie i Pieluchy) ---

@admin.register(Feeding)
class FeedingAdmin(admin.ModelAdmin):
    list_display = ('baby', 'feeding_type', 'start_time', 'amount_ml')
    # list_filter: Dodaje panel boczny z filtrami – wymóg projektowy ułatwiający analizę danych
    list_filter = ('feeding_type', 'start_time') 
    # search_fields: Dodaje pasek wyszukiwania – przeszukuje pola tekstowe (np. notatki)
    search_fields = ('notes',)

@admin.register(Diaper)
class DiaperAdmin(admin.ModelAdmin):
    list_display = ('baby', 'status', 'time')
    list_filter = ('status', 'time')

# --- 4. MAGAZYN I ALERTY ---

@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ('item_name', 'quantity', 'low_stock_alert')
    list_filter = ('item_name',)
    search_fields = ('item_name',)

    # Dynamiczna metoda statusu magazynu:
    # Pozwala na wizualne wyróżnienie rekordów wymagających uwagi.
    def low_stock_alert(self, obj):
        # Wywołujemy logikę biznesową sprawdzającą stan magazynowy z modelu Inventory
        if obj.is_low_stock():
            return "⚠️ KUP PIELUCHY!"
        return "W normie"
    
    low_stock_alert.short_description = "Status Magazynu"