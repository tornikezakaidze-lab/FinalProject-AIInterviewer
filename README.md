# AI Interviewer — Aldagi Workflow Discovery

ალდაგის AI ავტომატიზაციისა და ტრანსფორმაციის დეპარტამენტის **AI Interviewer** ატარებს ადაპტურ, სტრუქტურირებულ ინტერვიუს თანამშრომლის ყოველდღიური სამუშაო პროცესების შესასწავლად და ავტომატიზაციის კანდიდატების გამოსავლენად.

ინტერვიუ **არ არის** KPI-ების ან თანამშრომლის პროდუქტიულობის შეფასება. სისტემა არ ითხოვს სახელს ან სხვა პირად საიდენტიფიკაციო მონაცემებს (PII); ინახება მხოლოდ დეპარტამენტი, პოზიცია და სამუშაო პროცესების აღწერა ლოკალურად JSON ფორმატში.

## ძირითადი მახასიათებლები

- **ადაპტური ინტერვიუ (5–12 კითხვა):** ფარავს 6 სავალდებულო თემას (ამოცანები, სიხშირე, დრო, სისტემები, შეფერხებები, რუტინული პროცესები).
- **მოდელის Fallback მექანიზმი:** საწყის ეტაპზე იყენებს სწრაფ მოდელს (`gemini-2.5-flash`), ხოლო ტაიმაუტის (`LLM_TIMEOUT_SECONDS`) ან შეცდომის შემთხვევაში ავტომატურად გადადის უფრო ძლიერ მოდელზე (`gemini-2.5-pro`).
- **უსაფრთხოება და Guardrails:** Prompt Injection-ისგან დაცვა (`<პასუხი>` და `<დიალოგი>` იზოლაცია), PII ფილტრაცია და ნულოვანი ჰალუცინაციის (`Zero Fabrication`) წესები Few-shot (10 კარგი / 10 ცუდი) მაგალითებით.
- **სტრუქტურირებული შეჯამება:** აგენერირებს Pydantic სქემით ვალიდირებულ JSON რეპორტს.

## ტექნოლოგიური სტეკი

- Python 3.12+
- FastAPI & Uvicorn
- Pydantic V2 & `pydantic-settings`
- Google Gen AI SDK — Vertex AI Gemini (`europe-west1`)
- ლოკალური JSON სესიების საცავი (`data/sessions/`)
- `pytest` ტესტირებისთვის

## პროექტის სტრუქტურა

```text
app/
  main.py                 FastAPI აპლიკაცია და API ენდფოინტები
  config.py               გარემოს პარამეტრები (Pydantic Settings)
  schemas.py              Pydantic მოდელები (სესია, სვლები, შეჯამება)
  llm.py                  Gemini-თან კავშირი, Retry და Timeout Fallback ლოგიკა
  services/
    interview.py          ინტერვიუს დიალოგისა და თემების კონტროლის ლოგიკა
    summary.py            ტრანსკრიპტის სტრუქტურირებული შეჯამება
  storage/
    store.py              სესიების JSON შენახვა/წაკითხვა
  prompts/
    interviewer.txt       ინტერვიუერის სისტემური პრომპტი + 10/10 Few-shot მაგალითი
    summary.txt           შეჯამების ანალიტიკური პრომპტი
  static/                 ვებ-ინტერფეისი (Chat & Manager View)
tests/
  personas.md             6 სინთეზური სატესტო პერსონა (ალდაგის კონტექსტით)
  test_interview.py       ინტერვიუს ნაკადისა და ლიმიტების Unit ტესტები
  test_store.py           სესიების შენახვის Unit ტესტები
data/
  sessions/               გაშვებისას შექმნილი სესიების JSON ფაილები
```

## ლოკალური გაშვება

1. PowerShell-ში, პროექტის ძირეულ დირექტორიაში შექმენით და გაააქტიურეთ ვირტუალური გარემო:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

2. შეავსეთ `.env` ფაილი Google Cloud პროექტის პარამეტრებით:

```dotenv
GCP_PROJECT=your-project-id
GCP_LOCATION=europe-west1
MODEL_NAME=gemini-2.5-flash
FALLBACK_MODEL_NAME=gemini-2.5-pro
LLM_TIMEOUT_SECONDS=15.0
MIN_QUESTIONS=5
MAX_QUESTIONS=12
```

3. გაიარეთ Vertex AI ავტორიზაცია ერთ-ერთი მეთოდით:

Service Account JSON გასაღებით:

```powershell
$env:GOOGLE_APPLICATION_CREDENTIALS="aldagi-vertex-key.json"
```

ან Google Cloud CLI-ით:

```powershell
gcloud auth application-default login
```

4. გაუშვით სერვერი:

```powershell
uvicorn app.main:app --reload
```

Swagger UI ხელმისაწვდომია მისამართზე: <http://127.0.0.1:8000/docs>

## API ენდფოინტები

| მეთოდი და მისამართი | მოთხოვნა | პასუხი |
|---|---|---|
| `GET /health` | — | `{"status": "ok"}` |
| `POST /api/interviews` | `{"department": "...", "position": "..."}` | `session_id` და პირველი `question` |
| `POST /api/interviews/{interview_id}/answers` | `{"answer": "..."}` | `finished`, შემდეგი `question` (ან `null`), `questions_asked`, `topics_covered` |
| `POST /api/interviews/{interview_id}/summary` | — | `InterviewSummary` (`department`, `position`, `routine_tasks`, `frequency_and_time`, `systems_used`, `problems_and_bottlenecks`, `automation_candidates`, `overall_summary`) |

## ტესტირება

კოდის Unit ტესტების გაშვება:

```powershell
pytest -v
```

AI დიალოგისა და ხარისხის სიმულაციური ტესტირებისთვის გამოიყენეთ `tests/personas.md`-ში აღწერილი 6 სინთეზური პერსონა.