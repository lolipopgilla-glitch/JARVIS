# -*- coding: utf-8 -*-
"""
J.A.R.V.I.S. na PC — asystent glosowy jak z Iron Mana, po polsku.

Instalacja (raz):
    pip install SpeechRecognition pyttsx3 pyaudio

Uruchomienie:
    python jarvis.py

Bez mikrofonu tez dziala — wpisz polecenie i nacisnij Enter.
Wyjscie: powiedz albo wpisz "do widzenia".
"""

import datetime
import random
import re
import webbrowser

try:
    import pyttsx3
    _tts = pyttsx3.init()
    for voice in _tts.getProperty("voices"):
        if "pol" in (voice.name or "").lower() or "pl" in (voice.id or "").lower():
            _tts.setProperty("voice", voice.id)
            break
    _tts.setProperty("rate", 175)
except Exception:
    _tts = None

try:
    import speech_recognition as sr
    _rec = sr.Recognizer()
    _mic = sr.Microphone()
except Exception:
    _rec = None
    _mic = None

JOKES = [
    "Dlaczego programista nie lubi ciemności? Bo tam są same błędy.",
    "Jak nazywa się ryba bez oczu? Ryba. A z jednym okiem? Rba.",
    "Co mówi jeden bit do drugiego? Spotkamy się w bajcie.",
    "Dlaczego komputer poszedł do lekarza? Bo miał wirusa.",
]

SITES = {
    "youtube": ("https://www.youtube.com", "YouTube"),
    "google": ("https://www.google.com", "Google"),
    "tiktok": ("https://www.tiktok.com", "TikToka"),
    "roblox": ("https://www.roblox.com", "Robloxa"),
    "github": ("https://github.com", "GitHuba"),
}


def speak(text):
    print("J.A.R.V.I.S.:", text)
    if _tts:
        _tts.say(text)
        _tts.runAndWait()


def normalize(s):
    table = str.maketrans("ąćęłńóśźż", "acelnoszz")
    return s.lower().translate(table).strip()


def handle(raw):
    """Zwraca False, gdy trzeba zakonczyc."""
    q = normalize(raw)
    if not q:
        return True

    if "godzin" in q or q == "czas":
        now = datetime.datetime.now()
        speak(f"Jest godzina {now.hour}:{now.minute:02d}.")
    elif "dzien" in q or "data" in q:
        speak("Dziś jest " + datetime.date.today().strftime("%d.%m.%Y") + ".")
    elif "zart" in q:
        speak(random.choice(JOKES))
    elif "kim jestes" in q or "jak masz na imie" in q:
        speak("Jestem J.A.R.V.I.S. — Just A Rather Very Intelligent System. Do usług.")
    elif any(w in q for w in ("czesc", "hej", "dzien dobry", "witaj")):
        speak("Witam. Wszystkie systemy sprawne. W czym mogę pomóc?")
    elif "jak sie masz" in q:
        speak("Wszystkie systemy działają w stu procentach. Dziękuję za pytanie.")
    elif "dziek" in q:
        speak("Cała przyjemność po mojej stronie.")
    elif "iron man" in q or "tony stark" in q:
        speak("Pan Stark jest obecnie niedostępny. Ale ja jestem do Twojej dyspozycji.")
    elif q.startswith(("wyszukaj", "szukaj", "znajdz")):
        what = re.sub(r"^(wyszukaj|szukaj|znajdź|znajdz)\s+", "", raw, flags=re.I)
        speak("Szukam: " + what)
        webbrowser.open("https://www.google.com/search?q=" + what.replace(" ", "+"))
    elif any(name in q for name in SITES):
        for name, (url, label) in SITES.items():
            if name in q:
                speak("Otwieram " + label + ".")
                webbrowser.open(url)
                break
    elif "policz" in q or re.search(r"\d", q):
        expr = q.replace("policz", "").replace("razy", "*").replace("x", "*")
        expr = expr.replace("plus", "+").replace("minus", "-")
        expr = expr.replace("podzielone przez", "/")
        expr = re.sub(r"[^0-9+\-*/.() ]", "", expr).strip()
        try:
            value = eval(expr, {"__builtins__": {}}, {})  # tylko cyfry i operatory
            speak(f"Wynik to {value}.")
        except Exception:
            speak("Nie udało mi się tego policzyć.")
    elif any(w in q for w in ("do widzenia", "papa", "zegnaj", "koniec")):
        speak("Do zobaczenia. Będę czuwał nad systemami.")
        return False
    else:
        speak("Rozumiem. Niestety nie mam jeszcze tej funkcji, ale uczę się każdego dnia.")
    return True


def listen():
    if not (_rec and _mic):
        return None
    with _mic as source:
        print("Słucham... (albo wpisz polecenie)")
        _rec.adjust_for_ambient_noise(source, duration=0.4)
        try:
            audio = _rec.listen(source, timeout=6, phrase_time_limit=8)
        except Exception:
            return None
    try:
        return _rec.recognize_google(audio, language="pl-PL")
    except Exception:
        return None


def main():
    speak("Dzień dobry. Jestem J.A.R.V.I.S. Wydaj polecenie.")
    while True:
        heard = listen()
        if heard:
            print("Ty:", heard)
            if not handle(heard):
                break
            continue
        try:
            typed = input("Ty (wpisz polecenie): ")
        except (EOFError, KeyboardInterrupt):
            break
        if not handle(typed):
            break


if __name__ == "__main__":
    main()
