# SmartCalc AI – Advanced Full-Stack Calculator Platform

SmartCalc AI is a production-grade, enterprise-ready full-stack calculator platform that integrates standard calculations, scientific modes, real-time financial loan EMI computers, BMI diagnostic engines, unit converters, and conversational AI voice processing (Web Speech API).

The platform uses a modern microservices architecture built for high performance, database auditing, background queueing, caching, and simple containerized deployment.

---

## 🏗️ System Architecture

SmartCalc AI is composed of the following services:

1. **Frontend UI (React.js + Vite)**: A premium glassmorphism dark-themed dashboard styled with Tailwind CSS and Framer Motion. Uses Redux Toolkit for state management, Recharts for interactive operational telemetry, and Lucide React for iconography.
2. **Backend API (Django REST Framework)**: Core math solvers, AI parsers, authentication handlers, preference settings, and analytic aggregators.
3. **Database (PostgreSQL)**: Transaction audit logs, saved formulas, user preferences, and activity metrics.
4. **Message Broker & Cache (Redis)**: Speeds up dashboard loading via cached analytics and acts as the Celery task queue broker.
5. **Background Task Worker (Celery)**: Offloads logs creation and user activity audits asynchronously from the HTTP request-response cycle to keep API response times minimal.
6. **Reverse Proxy (Nginx)**: Directs client traffic: `/api/` and `/admin/` are proxied to Gunicorn, and static resources/web apps are routed to the SPA.

```mermaid
graph TD
    Client[Client Browser / Web App] -->|Port 80| Nginx[Nginx Reverse Proxy]
    Nginx -->|/| Frontend[React SPA / Vite]
    Nginx -->|/api/ & /admin/| Backend[Django DRF API]
    Backend -->|Read/Write| DB[(PostgreSQL Database)]
    Backend -->|Read/Write Cache| Redis[(Redis Broker/Cache)]
    Celery[Celery Task Worker] -->|Listen for logs| Redis
    Celery -->|Write async| DB
```

---

## ✨ Features

- **Multi-Mode Console**:
  - *Standard Mode*: Basic mathematical evaluations.
  - *Scientific Mode*: Trigonometric, logarithmic, and power functions.
  - *Financial Mode*: Input Principal, Rate, and Months to calculate monthly Loan EMIs.
  - *BMI Diagnostics*: Computes BMI values with health classification feedback.
  - *Metric Converter*: Temperature (°F/°C), Length (km/mi), and Weight (kg/lbs) conversions.
  - *AI Parser*: Translates plain language instructions (e.g. *"what is 15% of 8500"*, *"split 4500 among 4 people with 18% tax"*) into evaluable expressions.
- **Web Speech API integration**: Live voice dictation and transcription inside the AI parser.
- **Analytics Dashboard**: Interactive charts showing total transactions, execution distributions (modes), and emotional resonance (sentiment breakdown).
- **Transaction Logs**: Audit tables with server-side archiving, pagination, local CSV/PDF downloads, and logs purging.
- **Saved Formulas**: Custom formula registrar allowing users to store reusable algebraic equations (e.g., `sqrt(a^2 + b^2)`) and run them in real time with custom inputs.

---

## 📂 Directory Layout

```text
smartcalc-ai/
├── docker-compose.yml          # Local orchestration setup
├── .env.example                # Template for environment settings
├── nginx/                      # Nginx reverse proxy configuration
│   ├── Dockerfile
│   └── default.conf
├── backend/                    # Python Django REST Framework
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── manage.py
│   ├── smartcalc/              # Django Settings & Celery
│   └── api/                    # REST Views, Serializers, Models, Tasks, Parser
└── frontend/                   # React JS SPA
    ├── Dockerfile
    ├── package.json
    ├── tailwind.config.js
    ├── index.html
    └── src/                    # Main, App, Store, Pages, Components, CSS
```

---

## 🚀 Getting Started (Local Development)

### Prerequisites
- Install **Docker** and **Docker Compose** on your system.

### Configuration
1. Clone the repository and navigate to `smartcalc-ai`.
2. Copy the example environment template:
   ```bash
   cp .env.example .env
   ```
3. Open `.env` and fill in any customized database credentials or OpenAI API Keys if you wish to use LLM-based natural language parsing (otherwise it defaults to the local rule parser).

### Launching the platform
Boot all services using Docker Compose:
```bash
docker-compose up --build
```

Once all containers are successfully built and run:
- Open the application at **`http://localhost`**
- API docs (Swagger UI) are available at **`http://localhost:8000/api/schema/swagger-ui/`**
- Django admin console is available at **`http://localhost:8000/admin/`**

---

## 🧪 Testing

### Backend tests
To run the automated pytest suite locally, ensure python dependencies are installed:
```bash
cd backend
pytest
```
