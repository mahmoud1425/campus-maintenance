# Campus Maintenance Reporter

Students and staff report broken facilities (lights, taps, furniture, IT). An admin assigns each
ticket to **one** technician, and the technician moves it to Closed.
Team 14 · Agile Software Engineering (SET 312). Test data only.

**Live app:** _paste your deployed URL here_

## Roles
| Role | Can do |
|---|---|
| Reporter | Create tickets, see only their own tickets |
| Admin | See all tickets, assign an Open ticket to a technician |
| Technician | See assigned tickets, move them forward one step at a time |

## Key rule (see `src/rules.py`)
A ticket has exactly one technician and its status moves one step only:
`Open -> Assigned -> In Progress -> Resolved -> Closed`. Only the assigned technician can change it.

## Run locally
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cd src && flask --app "webapp:create_app" run        # open http://127.0.0.1:5000
```
Test users (pick from the login page): `sara`, `omar` (reporters), `tech_ali`, `tech_mona`
(technicians), `admin`.

## Run with Docker
```bash
docker build -t campus-maintenance .
docker run -p 8000:8000 campus-maintenance           # open http://localhost:8000
```

## Test
```bash
flake8 src tests features                            # linter
pytest --cov=src --cov-fail-under=80                 # unit + app tests (TDD)
behave                                               # Gherkin scenarios (BDD)
```

## Deploy (Render, free)
New > Web Service > connect this repo > Runtime: Docker > deploy. Copy the URL into this README.

## Structure
`src/` app code · `tests/` unit tests · `features/` Gherkin + steps ·
`.github/workflows/ci.yml` CI · `docs/project/` agile documents.
