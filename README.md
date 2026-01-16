# 📋 Task Planner - Aplikacja wspierająca zarządzanie zadaniami i tablicami projektowymi

Projekt studencki przedstawiający aplikację do zarządzania zadaniami i tablicami projektowymi z wykorzystaniem FastAPI, MongoDB i vanilla JavaScript.

## 🏗️ Architektura

Projekt wykorzystuje czystą architekturę warstwową wzorowaną na Java Spring Boot:

```
app/
├── models/          # Modele danych (Pydantic)
├── repositories/    # Warstwa dostępu do danych (MongoDB)
├── services/        # Logika biznesowa
├── routers/         # Endpointy API (FastAPI)
├── db.py           # Konfiguracja bazy danych
├── config.py       # Konfiguracja aplikacji
├── main.py         # Punkt wejścia aplikacji
└── seed.py         # Skrypt zasilania bazy
```

## 🎯 Funkcjonalności

### TaskBoard
- ✅ Pola: nazwa, projekt (namespace), created_at, ended_at, is_done
- ✅ Tworzenie tablic z przypisaniem do projektu (domyślnie "INNE")
- ✅ Ustawianie priorytetu (low/medium/high) i deadline
- ✅ Ręczne zamykanie tablicy (tylko gdy wszystkie zadania są ukończone)
- ✅ Automatyczne otwieranie tablicy przy dodaniu nowego zadania
- ✅ Statystyki: liczba zadań, progress, zadania po deadline
- ✅ Agregacja czasu: planowany vs rzeczywisty

### Task
- ✅ Przypisanie do TaskBoard (relacja jednostronna)
- ✅ Możliwość oznaczenia jako zakończony
- ✅ Pola do wypełnienia: Tytuł, priorytet, deadline, oczekiwany czas realizacji, faktyczny czas realizacji
- ✅ Automatyczne daty: created_at, ended_at
- ✅ Automatyczne daty: created_at, ended_at

### Agregacje MongoDB
- ✅ Liczba tablic ogólnie, tablic ukończonych, oraz zadań per projekt
- ✅ Statystyki tablicy: liczba zadań, ukończone zadania, progress (%), zadania po deadline

## 🚀 Instalacja i uruchomienie

### Wymagania
- Python 3.10+
- MongoDB (lokalnie lub w Docker)
- Przeglądarka internetowa

### Krok 1: MongoDB
```bash
# Opcja A: Lokalna instalacja MongoDB
# Upewnij się, że MongoDB działa na localhost:27017

# Opcja B: Docker
docker run -d -p 27017:27017 --name mongodb mongo:latest
```

### Krok 2: Backend
```bash
# Klonowanie/pobranie projektu
cd task-planner

# Utworzenie środowiska wirtualnego
python -m venv venv

# Aktywacja (Windows)
venv\Scripts\activate

# Aktywacja (Linux/Mac)
source venv/bin/activate

# Instalacja zależności
pip install -r requirements.txt

# Zasilenie bazy danymi demo (opcjonalnie)
python -m app.seed

# Uruchomienie serwera
python -m app.main
```

Serwer uruchomi się na: **http://localhost:8000**

Dokumentacja API (Swagger): **http://localhost:8000/docs**

### Krok 3: Frontend
```bash
# W nowym terminalu, w katalogu frontend/
# Otwórz index.html w przeglądarce lub użyj prostego serwera HTTP:

# Python
python -m http.server 8080

# Node.js
npx http-server -p 8080
```

Frontend będzie dostępny na: **http://localhost:8080**

## 📡 API Endpoints

### TaskBoards
- `POST /boards/` - Utwórz tablicę
- `GET /boards/` - Pobierz wszystkie tablice (opcjonalnie: ?project=nazwa)
- `GET /boards/{id}` - Pobierz tablicę po ID
- `GET /boards/{id}/tasks` - Pobierz zadania z tablicy
- `GET /boards/{id}/statistics` - Pobierz statystyki tablicy
- `PUT /boards/{id}` - Aktualizuj tablicę
- `POST /boards/{id}/close` - Zamknij tablicę (manual)
- `POST /boards/{id}/reopen` - Otwórz ponownie tablicę
- `DELETE /boards/{id}` - Usuń tablicę

### Tasks
- `POST /tasks/` - Utwórz zadanie
- `GET /tasks/` - Pobierz wszystkie zadania
- `GET /tasks/{id}` - Pobierz zadanie po ID
- `PUT /tasks/{id}` - Aktualizuj zadanie
- `POST /tasks/{id}/close` - Zamknij zadanie
- `POST /tasks/{id}/reopen` - Otwórz ponownie zadanie
- `POST /tasks/{id}/time` - Dodaj czas do devoted_time
- `DELETE /tasks/{id}` - Usuń zadanie

### Projekty
- `GET /boards/projects` - Pobierz listę wszystkich projektów

## 🎨 Frontend Features

- **3 główne zakładki**:
  - TaskBoards - widok wszystkich tablic
  - Tasks - widok wszystkich zadań
  - Projects - podsumowanie projektów
- **Modalne okna** do tworzenia tablic i zadań
- **Szczegółowy widok tablicy** ze statystykami
- **Filtrowanie** po projektach
- **Kolorowe oznaczenia** priorytetów i statusów
- **Informacje o przeterminowanych** zadaniach

## 🔧 Konfiguracja
Plik `config.py` pozwala na dostosowanie:
- Ustawień bazy danych (host, port, nazwa bazy)

## 📊 Dane demonstracyjne

Skrypt `seed.py` tworzy:
- **5 TaskBoards** w różnych projektach
- **15 Tasks** z różnymi statusami i priorytetami
- Przykładowe dane **z przeterminowanymi** zadaniami
- Dane pokazujące **różne scenariusze** użycia