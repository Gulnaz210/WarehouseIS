# WarehouseIS — қоймадағы тауарларды есепке алу ақпараттық жүйесі

**Курс:** Қолданбалы ақпараттық жүйелердің бағдарламалық қамтамасыз етуі (2026)  
**Жоба:** WarehouseIS  
**Автор:** Студент — [аты-жөніңізді және тобыңызды жазыңыз]

## 1. Пәндік аймақтың сипаттамасы

WarehouseIS — қоймадағы тауарлардың есебін жүргізуге арналған ақпараттық жүйе. Жүйе қойма қызметкеріне тауарлар тізімін қарауға, іздеуге, санат бойынша сүзуге, жаңа тауар енгізуге, мәліметтерін өзгертуге және жоюға мүмкіндік береді. Сонымен қатар тауарлардың кірісі мен шығысы тіркеліп, қалдық автоматты түрде жаңартылады. Жүйе қоймадағы тауар құнын және аз қалған өнімдерді бақылауға көмектеседі.

## 2. Деректер архитектурасы (ER-диаграмма)

ER-диаграмма: `docs/er_diagram.png`

Негізгі кестелер:
- **Categories** — тауар санаттары. Бір санатта бірнеше тауар болуы мүмкін.
- **Suppliers** — жеткізушілер. Бір жеткізуші бірнеше тауар жеткізе алады.
- **Products** — тауарлар; санат пен жеткізушіге сыртқы кілт арқылы байланысады.
- **StockMovements** — тауарлардың кіріс/шығыс операциялары. Бір тауарда бірнеше қозғалыс жазбасы болады.

Байланыстар: Categories 1:N Products; Suppliers 1:N Products; Products 1:N StockMovements.

## 3. Технологиялық стек

- **Backend:** Python 3.12, FastAPI, Uvicorn
- **Database / ORM:** SQLite, SQLModel (SQLAlchemy)
- **Frontend UI:** Streamlit, Requests, Pandas
- **DevOps:** Docker, Docker Compose
- **Testing:** pytest, FastAPI TestClient, httpx
- **AI tools:** VS Code AI assistant / Copilot (код құрылымын дайындау және тексеру кезінде көмекші құрал ретінде)

## 4. Жергілікті іске қосу нұсқаулығы

### Алдын ала талаптар
Docker Desktop және Docker Compose орнатылған болуы керек.

### Іске қосу
```bash
git clone https://github.com/Gulnaz210/WarehouseIS.git
cd WarehouseIS
docker compose up --build
```

Қызметтер:
- Frontend: http://localhost:8501
- Backend API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs

Backend іске қосылғанда `seed.py` бастапқы 3 санат, 3 жеткізуші және 3 тауар дерегін база бос болса автоматты түрде енгізеді. Қайта іске қосқанда қайталанбайды.

Контейнерлерді тоқтату:
```bash
docker compose down
```

Деректерді де толық өшіру қажет болса:
```bash
docker compose down -v
```
**Ескерту:** `-v` командасы Docker volume ішіндегі деректер базасын да жояды.

## 5. Тестілеуді іске қосу

Виртуалды ортаны іске қосып, тәуелділіктерді орнатыңыз:
```bash
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Тесттер:
```bash
python -m pytest -v
```

## 6. Жобаның құрылымы

```text
WarehouseIS/
├── app/
│   ├── database/
│   │   ├── db.py
│   │   └── models.py
│   ├── routers/
│   │   └── items.py
│   ├── frontend/
│   │   └── ui.py
│   ├── main.py
│   └── schemas.py
├── tests/
│   └── test_api.py
├── docs/
│   └── er_diagram.png
├── .dockerignore
├── .gitignore
├── .env.example
├── Dockerfile
├── Dockerfile.frontend
├── docker-compose.yml
├── requirements.txt
├── seed.py
└── README.md
```

## 7. API мүмкіндіктері

| Әдіс | Endpoint | Мақсаты |
|---|---|---|
| GET | `/products` | Барлық тауарды алу |
| GET | `/products/{id}` | Бір тауарды алу |
| POST | `/products` | Тауар қосу |
| PUT | `/products/{id}` | Тауарды өзгерту |
| DELETE | `/products/{id}` | Тауарды жою |
| GET | `/categories` | Санаттар тізімі |
| GET | `/suppliers` | Жеткізушілер тізімі |
| GET | `/movements` | Қозғалыстар тарихы |
| POST | `/products/{id}/movements` | Кіріс/шығыс операциясын тіркеу |

## 8. Қауіпсіздік және деректерді сақтау

- Кіріс деректері Pydantic схемалары арқылы тексеріледі.
- Жоқ тауарға сұраныс жіберілгенде API 404 қатесін қайтарады.
- Белгісіз санат немесе жеткізуші үшін 400 қатесі қайтарылады.
- Қоймада жеткіліксіз қалдық болса, тауар шығысына рұқсат берілмейді.
- SQLite деректері Docker named volume ішінде сақталады.
- `venv`, `.env`, кэш және жергілікті деректер базасы Git/Docker контекстіне қосылмайды.
