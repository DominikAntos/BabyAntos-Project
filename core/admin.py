from django.contrib import admin
from .models import Baby, Feeding, Diaper, Inventory, Sleep, Weight, Lullaby

# --- 1. INLINES (Relacje wewnątrz jednego widoku) ---
# Pozwalają edytować karmienia i pieluchy bezpośrednio na stronie dziecka.

class FeedingInline(admin.TabularInline):
    model = Feeding
    extra = 1 

class DiaperInline(admin.TabularInline):
    model = Diaper
    extra = 1

# --- 2. KONFIGURACJA MODELU DZIECKA ---

@admin.register(Baby)
class BabyAdmin(admin.ModelAdmin):
    # 'user' zamiast 'parent', aby było zgodne z Twoim modelem
    list_display = ('name', 'user', 'birth_date', 'age_display')
    inlines = [FeedingInline, DiaperInline]

    def age_display(self, obj):
        return f"{obj.age_in_days} dni"
    
    age_display.short_description = "Wiek dziecka"

# --- 3. KONFIGURACJA ZDARZEŃ (Spełnia wymogi list_display, list_filter, search_fields) ---

@admin.register(Feeding)
class FeedingAdmin(admin.ModelAdmin):
    list_display = ('baby', 'get_feeding_type_display', 'start_time', 'amount_ml')
    list_filter = ('feeding_type', 'start_time', 'baby') 
    search_fields = ('notes', 'baby__name')

@admin.register(Diaper)
class DiaperAdmin(admin.ModelAdmin):
    list_display = ('baby', 'get_status_display', 'time')
    list_filter = ('status', 'time', 'baby')

# --- 4. MAGAZYN I DYNAMICZNE ALERTY ---

@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    # Używamy metody 'status_magazynu' zdefiniowanej w MODELS.PY
    # Django automatycznie rozpozna mark_safe i wyświetli kolory
    list_display = ('item_name', 'quantity', 'status_magazynu')
    list_filter = ('item_name',)
    search_fields = ('item_name',)

# --- 5. POZOSTAŁE MODELE (Dla kompletności panelu) ---

@admin.register(Sleep)
class SleepAdmin(admin.ModelAdmin):
    list_display = ('baby', 'start_time', 'end_time')

@admin.register(Weight)
class WeightAdmin(admin.ModelAdmin):
    list_display = ('baby', 'date', 'value')

@admin.register(Lullaby)
class LullabyAdmin(admin.ModelAdmin):
    list_display = ('baby', 'keywords', 'created_at')
    readonly_fields = ('content', 'created_at') # Kołysanek AI nie edytujemy, tylko czytamy