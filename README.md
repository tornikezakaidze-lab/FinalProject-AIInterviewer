# AI Interviewer

ალდაგის AI ავტომატიზაციისა და ტრანსფორმაციის დეპარტამენტის AI Interviewer ატარებს სტრუქტურირებულ ინტერვიუს თანამშრომლის ყოველდღიური პროცესების გასაცნობად და შესაძლო ავტომატიზაციის კანდიდატების გამოსავლენად. ინტერვიუ არ არის KPI-ების ან თანამშრომლის პროდუქტიულობის შეფასება. სისტემა არ ითხოვს სახელს ან სხვა საიდენტიფიკაციო მონაცემებს; ინტერვიუს პასუხები ინახება ლოკალურად JSON ფორმატში.

## ტექნოლოგიური სტეკი

- Python 3.12
- FastAPI
- Pydantic V2
- Google Gen AI SDK — Vertex AI Gemini
- ლოკალური JSON ფაილები სესიების შესანახად

## პროექტის სტრუქტურა

```text
app/
  main.py                 FastAPI აპლიკაცია და API ენდფოინტები
  config.py               გარემოს პარამეტრები
  schemas.py              Pydantic მოდელები
  llm.py                  Gemini-თან ცენტრალიზებული კავშირი
  services/
    interview.py          ინტერვიუს დიალოგის ლოგიკა
    summary.py            ინტერვიუს შეჯამება
  storage/
    store.py              სესიების JSON შენახვა/წაკითხვა
  prompts/                ინტერვიუსა და შეჯამების სისტემური პრომპტები
  static/                 ვებ-ინტერფეისი
tests/                    pytest ტესტები
data/
  sessions/               გაშვებისას შექმნილი სესიების JSON ფაილები
  samples/                მაგალითების მონაცემები
```

## ლოკალური გაშვება

PowerShell-ში, პროექტის ძირეულ დირექტორიაში:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env` ფაილში მიუთითეთ Google Cloud პროექტი და საჭირო პარამეტრები:

```dotenv
GCP_PROJECT=your-project-id
GCP_LOCATION=europe-west4
MODEL_NAME=gemini-2.5-flash
MIN_QUESTIONS=5
MAX_QUESTIONS=12
```

დააკონფიგურირეთ Google Cloud-ის Vertex AI ავტორიზაცია, შემდეგ გაუშვით აპლიკაცია:

```powershell
uvicorn app.main:app --reload
```

API დოკუმენტაცია ხელმისაწვდომია მისამართზე: <http://127.0.0.1:8000/docs>.

## API ენდფოინტები

| მეთოდი და მისამართი | მოთხოვნა | პასუხი |
|---|---|---|
| `GET /health` | მოთხოვნის ტანი არ აქვს | `{"status": "ok"}` |
| `POST /api/interviews` | `{"department": "...", "position": "..."}` | `session_id` და პირველი `question` |
| `POST /api/interviews/{interview_id}/answers` | `{"answer": "..."}` | `finished`, შემდეგი `question` (ან `null`), `questions_asked` და `topics_covered` |
| `POST /api/interviews/{interview_id}/summary` | მოთხოვნის ტანი არ აქვს | სტრუქტურირებული შეჯამება: `department`, `position`, `routine_tasks`, `frequency_and_time`, `systems_used`, `problems_and_bottlenecks`, `automation_candidates`, `overall_summary` |

ინტერვიუს დაწყებისას `department` და `position` სავალდებულოა. პასუხის მიღებისას `answer` უნდა შეიცავდეს თანამშრომლის პასუხს. შეჯამების ენდფოინტი იღებს ინტერვიუს ID-ს მისამართის პარამეტრით.

**შენიშვნა:** მიმდინარე `app/main.py`-ში შეჯამების ენდფოინტი ჯერ არ არის დამატებული; მისი გამოძახება იმუშავებს მხოლოდ შესაბამისი მარშრუტის დამატების შემდეგ.

## ტესტების გაშვება

```powershell
pytest
```