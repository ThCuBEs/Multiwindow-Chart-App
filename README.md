# Multiwindow-Chart-App

<br>

## 📈 Tiling Stock Dashboard
Ein Hochleistungs-Dashboard für Echtzeit-Marktdaten, inspiriert von Linux Tiling Window Managern.

Dieses Dashboard ermöglicht die hocheffiziente Visualisierung von Finanzdaten über die TwelveData API. Dank eines flexiblen Grid-Systems und Keybindings bietet es maximale Kontrolle über bis zu 80 gleichzeitige Chart-Fenster.

<br>

## ✨ Features
### 🖥️ Window Management & UI
Multi-Desktop System: 5 dedizierte Desktops zur Organisation verschiedener Assets.

Dynamisches Tiling: Bis zu 16 Fenster pro Desktop (insgesamt 80 Instanzen möglich).

Keyboard-First Workflow: Steuerung von Suche, Desktop-Wechsel sowie das Hinzufügen von Reihen/Spalten komplett über Keybindings.

Interactive Charts: Verschiedene Charttypen für detaillierte Analysen.

### ⚡ Echtzeit-Infrastruktur
Live-Daten: WebSocket-Integration für Livedaten-Streaming direkt in den Browser.
            Aktuell werden die LiveDaten nur gesendet und noch nicht in den Charts angezeigt.
            
Zustandsmanagement: Persistenter State dank Zustand (Frontend) und Redis (Backend).

Heartbeat-Monitoring: Automatisierte Überwachung der WebSocket-Verbindungen.

<br>

## 📸 Screenshots
### Frontend 
<img width="1919" height="905" alt="Window_Screenshot" src="https://github.com/user-attachments/assets/79a77e29-2745-41ce-8748-0abd562555f3" />

<br>

<img width="1919" height="905" alt="Window_Charttypes_Screenshot" src="https://github.com/user-attachments/assets/0aedac18-a694-4bc9-b0bc-ce3dc792a865" />

<br>

<img width="1919" height="908" alt="Search_Screenshot" src="https://github.com/user-attachments/assets/eb3eac2f-5c71-464a-9abd-d7cc674f7771" />

<br>

### CMD
<img width="1917" height="1021" alt="Debug_Screenshot" src="https://github.com/user-attachments/assets/bacf085a-bc44-4847-94c0-fe75a7173b9e" />

<br>

### Redis, TwelveData, Hearbeat [Daemons]
<img width="1919" height="1021" alt="Daemon_Screenshot" src="https://github.com/user-attachments/assets/b0d8e6f0-c7fe-4b0e-b09a-8abffbf0d6cf" />


<br>

## 🛠 Tech Stack
Frontend
Framework: React (Hooks)

State Management: Zustand

Styling: HTML5 & CSS3 (Custom Grid System)

Backend & Services
Core: Django & Django Channels (WebSockets)

Task Queue: Celery

Server: Uvicorn (ASGI) & Nginx (Reverse Proxy)

Data & Caching
Database: PostgreSQL (Historical Data)

Cache/Broker: Redis (Live-Data & Subscription Management)

<br>

## 🏗 Architektur & Daemons
Das Backend ist in spezialisierte Services unterteilt, um Skalierbarkeit und Stabilität zu garantieren:

TwelveData_Daemon: Verwaltet die WebSocket-Verbindung zur API und empfängt Rohdaten.

Redis_Daemon: Fungiert als zentraler Hub für Live-Daten und verwaltet die Client-Subskriptionen.

Heartbeat_Daemon: Überwacht aktiv die Integrität der Frontend-Verbindungen.

Django API: Handhabt die Suche nach Tickersymbolen und speichert historische Daten in Postgres.
