import os
import time
import streamlit as st
from google import genai
from datetime import date, timedelta

# 1. Inicjalizacja klienta Gemini
client = genai.Client()

# 2. Konfiguracja strony i zaawansowanego frontendu
st.set_page_config(page_title="AI Kreator Podrozy Pro", page_icon="✈️", layout="wide")

st.markdown("""
<style>
    .stButton>button {
        border-radius: 12px !important;
        background: linear-gradient(45deg, #FF4B4B, #FF8533) !important;
        color: white !important;
        border: none !important;
        padding: 12px 30px !important;
        font-weight: bold !important;
        font-size: 16px !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(255, 75, 75, 0.2) !important;
    }
    .stButton>button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(255, 75, 75, 0.4) !important;
    }
    h1 {
        font-family: 'Poppins', sans-serif !important;
        font-weight: 800 !important;
    }
</style>
""", unsafe_allow_html=True)

if 'lokalizacja_input' not in st.session_state:
    st.session_state.lokalizacja_input = ""

st.markdown("<h1 style='text-align: center; color: #FF4B4B;'>✈️ Inteligentny Kreator Podrozy Pro</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; font-size: 16px;'>Zaprojektuj swoja spersonalizowana wyprawe z interaktywnym frontendem, kosztorysem i trasa GPS</p>", unsafe_allow_html=True)
st.divider()

# 3. INTERAKTYWNE KAFELKI POPULARNYCH KIERUNKOW
st.write("### 🌟 Popularne kierunki na weekend (Kliknij, aby wybrac):")
kafelek1, kafelek2, kafelek3 = st.columns(3)

with kafelek1:
    if st.button("🇮🇹 Rzym, Wlochy", use_container_width=True):
        st.session_state.lokalizacja_input = "Rzym, Wlochy"
with kafelek2:
    if st.button("🇫🇷 Paryz, Francja", use_container_width=True):
        st.session_state.lokalizacja_input = "Paryz, Francja"
with kafelek3:
    if st.button("🇪🇸 Barcelona, Hiszpania", use_container_width=True):
        st.session_state.lokalizacja_input = "Barcelona, Hiszpania"

st.write("")

# 4. FORMULARZ UZYTKOWNIKA
col1, col2 = st.columns(2)

with col1:
    st.markdown("#### 🗺️ Kierunek i Czas")
    lokalizacja = st.text_input("Dokad sie wybierasz? (Miasto, Panstwo)", value=st.session_state.lokalizacja_input, placeholder="np. Budapeszt, Wegry")
    
    dzis = date.today()
    jutro = dzis + timedelta(days=3)
    wybrane_daty = st.date_input("Wybierz zakres dat Twojej podrozy:", value=(dzis, jutro), min_value=dzis)
    
    if isinstance(wybrane_daty, tuple) and len(wybrane_daty) == 2:
        data_start, data_koniec = wybrane_daty
        ilosc_dni = (data_koniec - data_start).days + 1
        st.info(f"📅 Twoja podroz potrwa: **{ilosc_dni} dni** (od {data_start} do {data_koniec})")
    else:
        ilosc_dni = 3
        data_start, data_koniec = dzis, jutro
        st.warning("Zaznacz date poczatkowa oraz koncowa w okienku kalendarza.")

with col2:
    st.markdown("#### 💰 Preferencje i Styl")
    budzet = st.selectbox("Twoj budzet:", ["Ekonomiczny (tanie jedzenie, darmowe atrakcje)", "Sredni (standardowe restauracje, platne muzea)", "Premium / Luksusowy"])
    styl = st.multiselect("Styl podrozowania (wybierz kilka):", ["Zabytki i historia", "Natura i trekking", "Muzea i sztuka", "Imprezy i zycie nocne", "Relaks i plazowanie", "Kuchnia i food tour"], default=["Zabytki i historia", "Kuchnia i food tour"])
    ekipa = st.selectbox("Z kim podrozujesz?", ["Solo", "Para", "Grupa znajomych", "Rodzina z dziecmi"])

wymagania = st.text_area("Dodatkowe wymagania (opcjonalnie):", placeholder="np. Jestem wegetarianinem, interesuje mnie powolne tempo zwiedzania...")

# 5. ZABEZPIECZONA LOGIKA GRAFIKI
if lokalizacja:
    search_term = lokalizacja.lower()
    if "budapeszt" in search_term or "budapest" in search_term or "węgry" in search_term or "wegry" in search_term:
        img_url = "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?q=80&w=1200&auto=format&fit=crop"
    elif "rzym" in search_term or "rome" in search_term:
        img_url = "https://images.unsplash.com/photo-1552832230-c0197dd311b5?q=80&w=1200&auto=format&fit=crop"
    elif "paryz" in search_term or "paris" in search_term:
        img_url = "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?q=80&w=1200&auto=format&fit=crop"
    elif "barcelona" in search_term:
        img_url = "https://images.unsplash.com/photo-1583422874117-1a0a73409460?q=80&w=1200&auto=format&fit=crop"
    else:
        img_url = "https://images.unsplash.com/photo-1488646953014-85cb44e25828?q=80&w=1200&auto=format&fit=crop"
    
    st.image(img_url, caption=f"Kierunek: {lokalizacja}", use_container_width=True)

st.divider()

# 6. URUCHOMIENIE GENEROWANIA I LOGIKA AI
if st.button("Generuj moj interaktywny plan podrozy ✨", type="primary", use_container_width=True):
    if not lokalizacja:
        st.error("Proszę podac lokalizacje docelowa!")
    else:
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        stages = [
            (20, "Sprawdzanie warunkow pogodowych dla wybranego okresu..."),
            (50, "Dobieranie optymalnych atrakcji turystycznych..."),
            (75, "Ustalanie logicznej trasy spacerowej i linkow GPS..."),
            (95, "Skladanie kosztorysu i listy pakowania...")
        ]
        
        for percent, text in stages:
            status_text.text(text)
            progress_bar.progress(percent)
            time.sleep(0.3)
            
        try:
            prompt = f"""
            Jestes profesjonalnym doradca turystycznym. Stworz kompleksowy przewodnik po polsku dla miejsca: {lokalizacja}.
            Czas trwania: {ilosc_dni} dni (od {data_start} do {data_koniec}). Budzet: {budzet}, Styl: {', '.join(styl)}, Ekipa: {ekipa}. Dodatkowe uwagi: {wymagania}.

            Wymagam bezwzglednego zachowania ponizszej struktury i uzycia dokladnie tych znacznikow sekcji jako separatorow tekstowych:

            [SEKCJA_PLAN]
            Rozpisz plan dzien po dniu. Dla kazdego dnia uzyj dokladnie takiego formatu:
            ### Dzien X: Nazwa Dnia
            - **Godzina - Nazwa Atrakcji**: Krótki opis. Dodaj obok link mapy: [Otworz trase tego dnia w Google Maps](https://www.google.com/maps/search/?api=1&query={lokalizacja}+atrakcje)
            - **Alternatywa na deszcz**: Opis atrakcji pod dachem w okolicy.

            [SEKCJA_KOSZTY]
            Stworz czytelna, czysta tabele Markdown z szacowanymi kosztami w PLN (Kategoria | Koszt | Opis). Na koncu tabeli napisz podsumowanie sumy kosztow.

            [SEKCJA_PAKOWANIE]
            Wypisz liste rzeczy do spakowania dopasowana do sezonu i kierunku. Kazda rzecz napisz w NOWEJ LINII, bez zadnych myslnikow, kropek i numerow (czysty tekst), na przyklad:
            Okulary przeciwsloneczne
            Wygodne buty
            Krem z filtrem

            [SEKCJA_INFORMACJE]
            Podaj nastepujace elementy:
            - **Quick Facts**: Waluta, gniazdka elektryczne.
            - **Mini-slowniczek**: 5 najwazniejszych zwrotow w lokalnym jezyku z tlumaczeniem.
            - **Playlista na droge**: Zaproponuj 5 klimatycznych utworow muzycznych powiazanych z tym krajem/miastem.
            """
            
            # ZMIANA: Uzycie najnowszego, w pelni wspieranego modelu gemini-2.5-flash
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
            )
            
            progress_bar.empty()
            status_text.empty()
            
            raw_text = response.text if response.text else ""
            
            if not raw_text:
                st.error("Otrzymano pusta odpowiedz z API. Sprobuj ponownie.")
            else:
                st.balloons()
                st.success("Twoj interaktywny przewodnik zostal wygenerowany pomyslnie!")
                
                # Bezpieczne cięcie tekstu z zabezpieczeniem przed awarią (Fallback)
                try:
                    plan_part = raw_text.split("[SEKCJA_PLAN]")[1].split("[SEKCJA_KOSZTY]")[0].strip()
                    koszty_part = raw_text.split("[SEKCJA_KOSZTY]")[1].split("[SEKCJA_PAKOWANIE]")[0].strip()
                    pakowanie_part = raw_text.split("[SEKCJA_PAKOWANIE]")[1].split("[SEKCJA_INFORMACJE]")[0].strip()
                    info_part = raw_text.split("[SEKCJA_INFORMACJE]")[1].strip()
                    uzyj_zakladek = True
                except Exception:
                    uzyj_zakladek = False

                if uzyj_zakladek:
                    # 7. FRONTEND TABULARNY (ZAKLADKI)
                    tab1, tab2, tab3, tab4 = st.tabs(["🗺️ Plan Dnia po Dniu", "💰 Koszty i Budzet", "🎒 Lista do Spakowania", "ℹ️ Przydatne Informacje"])
                    
                    with tab1:
                        st.markdown("### 🗺️ Spersonalizowany harmonogram podrozy")
                        dni = plan_part.split("### Dzien")
                        if len(dni) > 1:
                            for i, dzien_content in enumerate(dni[1:], start=1):
                                linia = dzien_content.split("\n")
                                tytul_dnia = linia[0].strip() if linia else f"Dzien {i}"
                                reszta_tekstu = "\n".join(linia[1:])
                                with st.expander(f"➔ Dzien {tytul_dnia}", expanded=(i==1)):
                                    st.markdown(reszta_tekstu)
                        else:
                            st.markdown(plan_part)
                    
                    with tab2:
                        st.markdown("### 💰 Szacowany kalkulator wydatkow")
                        st.markdown(koszty_part)
                        
                    with tab3:
                        st.markdown("### 🎒 Twoja interaktywna checklista do walizki")
                        st.write("Zaznaczaj rzeczy na ekranie podczas pakowania:")
                        linie_pakowania = pakowanie_part.split("\n")
                        for nr, rzecz in enumerate(linie_pakowania):
                            rzecz_clean = rzecz.strip()
                            if rzecz_clean:
                                st.checkbox(rzecz_clean, key=f"pack_{nr}")
                                
                    with tab4:
                        st.markdown("### ℹ️ Informacje praktyczne i ciekawostki kulturowe")
                        st.markdown(info_part)
                else:
                    # Awaryjny wyswietlacz pelnego tekstu, jesli AI nie zwroci znacznikow sekcji
                    st.warning("Tekst zostal wygenerowany w formacie klasycznym ze wzgledu na niestandardowa odpowiedz AI:")
                    st.markdown(raw_text)
                
                st.divider()
                
                # 8. EKSPORT DO PLIKU
                st.download_button(
                    label="📥 Pobierz caly plan jako plik TXT",
                    data=raw_text.replace("[SEKCJA_PLAN]","").replace("[SEKCJA_KOSZTY]","").replace("[SEKCJA_PAKOWANIE]","").replace("[SEKCJA_INFORMACJE]",""),
                    file_name=f"Plan_Podrozy_{lokalizacja.replace(' ','_')}.txt",
                    mime="text/plain; charset=utf-8",
                    use_container_width=True
                )
                    
        except Exception as e:
            progress_bar.empty()
            status_text.empty()
            st.error(f"Wystapil blad podczas komunikacji z API Gemini: {e}")