# Railway Deployment Notes

- Store `USERNAME` and `PASSWORD` as Railway environment variables instead of committing `.env`.
- Default start command: `python app.py` (or `gunicorn app:app` once you add production server support).
- Ensure port comes from `PORT` env var when you switch to hosted environments.
- Document team-specific rituals or approvals here as needed.
