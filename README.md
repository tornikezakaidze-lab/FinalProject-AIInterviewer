# AI Interviewer — Aldagi Workflow Discovery

ალდაგის AI ავტომატიზაციისა და ტრანსფორმაციის დეპარტამენტის **AI Interviewer** ატარებს ადაპტურ, სტრუქტურირებულ ინტერვიუს თანამშრომლის ყოველდღიური სამუშაო პროცესების შესასწავლად და ავტომატიზაციის კანდიდატების გამოსავლენად.

ინტერვიუ **არ არის** KPI-ების ან თანამშრომლის პროდუქტიულობის შეფასება. სისტემა არ ითხოვს სახელს ან სხვა პირად საიდენტიფიკაციო მონაცემებს (PII); ინახება მხოლოდ დეპარტამენტი, პოზიცია და სამუშაო პროცესების აღწერა ლოკალურად JSON ფორმატში.

## ძირითადი მახასიათებლები

- **ადაპტური ინტერვიუ (5–12 კითხვა):** ფარავს 6 სავალდებულო თემას (ამოცანები, სიხშირე, დრო, სისტემები, შეფერხებები, რუტინული პროცესები).
- **მოდელის Fallback მექანიზმი:** საწყის ეტაპზე იყენებს სწრაფ მოდელს (gemini-2.5-flash), ხოლო ტაიმაუტის ან შეცდომის შემთხვევაში ავტომატურად გადადის უფრო ძლიერ მოდელზე (gemini-2.5-pro).
- **უსაფრთხოება და Guardrails:** Prompt Injection-ისგან დაცვა, PII ფილტრაცია და ნულოვანი ჰალუცინაციის წესები Few-shot მაგალითებით.
- **სტრუქტურირებული შეჯამება:** აგენერირებს Pydantic სქემით ვალიდირებულ JSON რეპორტს.

## ტექნოლოგიური სტეკი

- Python 3.12+
- FastAPI & Uvicorn
- Pydantic V2 & pydantic-settings
- Google Gen AI SDK — Vertex AI Gemini (europe-west1)
- ლოკალური JSON სესიების საცავი (data/sessions/)
- pytest ტესტირებისთვის

## პროექტის სტრუქტურა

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
        interviewer.txt       ინტერვიუერის სისტემური პრომპტი + Few-shot მაგალითები
        summary.txt           შეჯამების ანალიტიკური პრომპტი
      static/                 ვებ-ინტერფეისი
    tests/
      personas.md             6 სინთეზური სატესტო პერსონა
      test_interview.py       ინტერვიუს ნაკადისა და ლიმიტების Unit ტესტები
      test_store.py           სესიების შენახვის Unit ტესტები
    data/
      sessions/               გაშვებისას შექმნილი სესიების JSON ფაილები

## ლოკალური გაშვება

1. შექმენით და გაააქტიურეთ ვირტუალური გარემო პროექტის ძირეულ დირექტორიაში:

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    Copy-Item .env.example .env

2. შეავსეთ .env ფაილი Google Cloud პროექტის პარამეტრებით:

    GCP_PROJECT=your-project-id
    GCP_LOCATION=europe-west1
    MODEL_NAME=gemini-2.5-flash
    FALLBACK_MODEL_NAME=gemini-2.5-pro
    LLM_TIMEOUT_SECONDS=15.0
    MIN_QUESTIONS=5
    MAX_QUESTIONS=12

3. გაიარეთ Vertex AI ავტორიზაცია Service Account JSON გასაღებით:

    $env:GOOGLE_APPLICATION_CREDENTIALS="aldagi-vertex-key.json"

ან Google Cloud CLI-ით:

    gcloud auth application-default login

4. გაუშვით სერვერი:

    uvicorn app.main:app --reload

Swagger UI ხელმისაწვდომია მისამართზე: http://127.0.0.1:8000/docs

## API ენდფოინტები

- GET /health — სერვერის სტატუსის შემოწმება
- POST /api/interviews — ახალი ინტერვიუს დაწყება (department, position)
- POST /api/interviews/{interview_id}/answers — თანამშრომლის პასუხის გაგზავნა და შემდეგი კითხვის მიღება
- POST /api/interviews/{interview_id}/summary — დასრულებული ინტერვიუს სტრუქტურირებული შეჯამება

## ტესტირება

Unit ტესტების გაშვება:

    pytest -v

AI დიალოგის სიმულაციური ტესტირებისთვის გამოიყენეთ tests/personas.md ფაილში აღწერილი 6 სინთეზური პერსონა.