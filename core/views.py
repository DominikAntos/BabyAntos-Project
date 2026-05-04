from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum, F, ExpressionWrapper, fields
from django.db.models.functions import TruncDate
import google.generativeai as genai

from .models import Baby, Feeding, Diaper, Inventory, Sleep, Weight, Lullaby
from .forms import FeedingForm, DiaperForm, SleepForm, WeightForm

# --- FUNKCJA POMOCNICZA ---
# Pozwala uniknąć powtarzania kodu wyszukiwania dziecka dla każdego widoku
def get_user_baby(user):
    return Baby.objects.filter(user=user).first()

# --- 1. DASHBOARD (Centrum dowodzenia) ---
@login_required 
def dashboard(request):
    # DYNAMICZNE FILTROWANIE: Pobieramy dziecko przypisane do zalogowanego użytkownika
    baby = get_user_baby(request.user)
    
    if not baby:
        # Jeśli nowy użytkownik nie ma jeszcze przypisanego dziecka, 
        # wyświetlamy komunikat zamiast błędu.
        return render(request, 'core/dashboard.html', {
            'error': 'Nie masz jeszcze przypisanego profilu dziecka. Skontaktuj się z adminem.'
        })

    # Wszystkie poniższe zapytania są teraz bezpieczne i dotyczą tylko 'baby' danego użytkownika
    last_feeding = Feeding.objects.filter(baby=baby).order_by('-start_time').first()
    last_diaper = Diaper.objects.filter(baby=baby).order_by('-time').first()
    
    low_stock = Inventory.objects.filter(quantity__lte=10)

    recent_feedings = Feeding.objects.filter(baby=baby).order_by('-start_time')[:5]
    recent_diapers = Diaper.objects.filter(baby=baby).order_by('-time')[:5]

    return render(request, 'core/dashboard.html', {
        'baby': baby,
        'last_feeding': last_feeding,
        'last_diaper': last_diaper,
        'low_stock': low_stock,
        'recent_feedings': recent_feedings,
        'recent_diapers': recent_diapers,
    })

# --- 2. STATYSTYKI ---
@login_required
def statistics(request):
    baby = get_user_baby(request.user)
    if not baby:
        return redirect('dashboard')

    today = timezone.now().date()
    date_list = [today - timedelta(days=i) for i in range(6, -1, -1)]
    common_labels = [d.strftime("%d.%m") for d in date_list]
    
    # Karmienia
    feeding_qs = Feeding.objects.filter(baby=baby, start_time__date__gte=date_list[0]) \
                                .annotate(date=TruncDate('start_time')) \
                                .values('date').annotate(count=Count('id'))
    f_map = {d['date']: d['count'] for d in feeding_qs}
    f_values = [f_map.get(d, 0) for d in date_list]

    # Pieluchy
    diaper_stats = Diaper.objects.filter(baby=baby, time__date__gte=date_list[0]) \
                                 .values('status').annotate(total=Count('status'))
    d_map_db = {item['status']: item['total'] for item in diaper_stats}
    d_labels = ['Siku 💧', 'Kupka 💩', 'Siku + Kupka ☢️']
    d_values = [d_map_db.get('wet', 0), d_map_db.get('dirty', 0), d_map_db.get('both', 0)]

    # Waga
    weight_data = Weight.objects.filter(baby=baby).order_by('date')
    w_labels = [w.date.strftime("%d.%m") for w in weight_data]
    w_values = [float(w.value) for w in weight_data]

    # Sen
    sleep_qs = Sleep.objects.filter(baby=baby, start_time__date__gte=date_list[0], end_time__isnull=False) \
                            .annotate(date=TruncDate('start_time')) \
                            .values('date').annotate(total_duration=Sum(ExpressionWrapper(
                                F('end_time') - F('start_time'), output_field=fields.DurationField())))
    s_map = {d['date']: round(d['total_duration'].total_seconds() / 3600, 1) if d['total_duration'] else 0 for d in sleep_qs}
    s_values = [s_map.get(d, 0) for d in date_list]

    return render(request, 'core/statistics.html', {
        'baby': baby, 'f_labels': common_labels, 'f_values': f_values,
        'd_labels': d_labels, 'd_values': d_values,
        'w_labels': w_labels, 'w_values': w_values,
        's_labels': common_labels, 's_values': s_values,
    })

# --- 3. MAGAZYN ---
@login_required
def inventory_list(request):
    items = Inventory.objects.all()
    labels = [i.item_name for i in items]
    values = [i.quantity for i in items]
    return render(request, 'core/inventory.html', {'items': items, 'labels': labels, 'values': values})

@login_required
def update_inventory(request, item_id):
    if request.method == "POST":
        item = get_object_or_404(Inventory, id=item_id)
        add_val = int(request.POST.get('add_value', 0))
        item.quantity += add_val
        item.save()
    return redirect('inventory_list')

# --- 4. DODAWANIE AKCJI ---
@login_required
def add_feeding(request):
    baby = get_user_baby(request.user)
    if request.method == "POST":
        form = FeedingForm(request.POST)
        if form.is_valid():
            f = form.save(commit=False)
            f.baby = baby # Przypisujemy dziecko zalogowanego usera
            f.save()
            return redirect('dashboard')
    return render(request, 'core/add_action.html', {'form': FeedingForm(), 'title': 'Dodaj Karmienie'})

@login_required
def add_diaper(request):
    baby = get_user_baby(request.user)
    if request.method == "POST":
        form = DiaperForm(request.POST)
        if form.is_valid():
            d = form.save(commit=False)
            d.baby = baby
            d.save()
            inv = Inventory.objects.filter(item_name__icontains='Pieluchy').first()
            if inv and inv.quantity > 0:
                inv.quantity -= 1
                inv.save()
            return redirect('dashboard')
    return render(request, 'core/add_action.html', {'form': DiaperForm(), 'title': 'Zmień Pieluchę'})

@login_required
def add_sleep(request):
    baby = get_user_baby(request.user)
    if request.method == "POST":
        form = SleepForm(request.POST)
        if form.is_valid():
            s = form.save(commit=False)
            s.baby = baby
            s.save()
            return redirect('dashboard')
    return render(request, 'core/add_action.html', {'form': SleepForm(), 'title': 'Zarejestruj Sen'})

@login_required
def add_weight(request):
    baby = get_user_baby(request.user)
    if request.method == "POST":
        form = WeightForm(request.POST)
        if form.is_valid():
            w = form.save(commit=False)
            w.baby = baby
            w.save()
            return redirect('dashboard')
    return render(request, 'core/add_action.html', {'form': WeightForm(), 'title': f'Zważ {baby.name if baby else "dziecko"}'})

# --- 5. KOŁYSANKA AI ---
@login_required
def generate_lullaby(request):
    ai_content = None
    baby = get_user_baby(request.user)
    
    if request.method == "POST":
        keywords = request.POST.get('keywords', '')
        genai.configure(api_key="SUPERTAJNYKOD")
        
        model_names = ['gemini-2.0-flash', 'gemini-2.5-flash', 'gemini-3-flash-preview']
        prompt = f"Napisz krótką kołysankę dla dziecka o imieniu {baby.name if baby else 'Maja'}. Słowa: {keywords}."

        for m_name in model_names:
            try:
                model = genai.GenerativeModel(m_name)
                response = model.generate_content(prompt)
                if response and response.text:
                    ai_content = response.text
                    break
            except Exception:
                continue

        if ai_content and baby:
            Lullaby.objects.create(baby=baby, keywords=keywords, content=ai_content)

    return render(request, 'core/lullaby.html', {'ai_content': ai_content, 'baby': baby})