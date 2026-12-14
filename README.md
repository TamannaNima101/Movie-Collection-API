# PHITRON — Module 8, Assignment 01
## Movie Collection API

A REST API built with FastAPI, Pydantic, and SQLite.

## 1. Project files

```text
Movie_Collection_API_FullMarks/
├── main.py
├── database.py
├── models.py
├── requirements.txt
├── README.md
└── movies.db          # Created automatically at startup
```

## 2. Requirements

- Python 3.10 or newer
- pip

## 3. Installation (Windows PowerShell)

Open PowerShell in the folder containing `main.py`.

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, you can install and run without activating:

```powershell
python -m pip install -r requirements.txt
```

## 4. Run the server

```powershell
python -m uvicorn main:app --reload
```

Open Swagger UI:

http://127.0.0.1:8000/docs

The `movies.db` file and `movies` table are created automatically at startup.

## 5. Required endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/movies` | Return all movies |
| GET | `/movies/{movie_id}` | Return one movie |
| POST | `/create_movies` | Create a movie |
| PUT | `/movies/{movie_id}` | Update a movie |
| DELETE | `/movies/{movie_id}` | Delete a movie |
| GET | `/movies/sort` | Sort movies |

## 6. POST example

Request: `POST /create_movies`

```json
{
  "movie_id": 1,
  "title": "Inception",
  "director": "Christopher Nolan",
  "genre": "thriller",
  "duration": 148,
  "rating": 4.8
}
```

Expected success status: `201 Created`.

## 7. PUT example

Request: `PUT /movies/1`

```json
{
  "title": "Inception",
  "director": "Christopher Nolan",
  "genre": "thriller",
  "duration": 148,
  "rating": 4.9
}
```

Do not send `movie_id` in the PUT body. The ID is taken from the URL.

Expected success status: `200 OK`.

## 8. Sorting examples

- `/movies/sort` — default: rating descending
- `/movies/sort?sort_by=duration&order=asc`
- `/movies/sort?sort_by=rating&order=desc`

Allowed `sort_by`: `duration`, `rating`.

Allowed `order`: `asc`, `desc`.

Invalid query values automatically return `422 Unprocessable Entity`.

## 9. Pydantic validation

- `genre` accepts only `action`, `comedy`, `drama`, or `thriller`.
- `duration` must be a positive integer.
- `rating` must be between 0 and 5 inclusive.
- Required fields cannot be missing.
- Unexpected request-body fields are rejected.

Invalid request bodies automatically return `422 Unprocessable Entity`.

## 10. Error and success status codes

| Situation | Status |
|---|---:|
| Successful GET | 200 |
| Successful POST | 201 |
| Successful PUT | 200 |
| Successful DELETE | 200 |
| Movie not found | 404 |
| Duplicate movie ID | 400 |
| Invalid body or query parameter | 422 |

## 11. Testing checklist in Swagger UI

1. Run `GET /movies` to see the current collection.
2. Run `POST /create_movies` with the sample JSON.
3. POST the same JSON again to check duplicate-ID handling (400).
4. Run `GET /movies/{movie_id}` with ID `1`.
5. Run `GET /movies/sort` with different query parameters.
6. Run `PUT /movies/{movie_id}` with the PUT sample JSON.
7. Try invalid genre, negative duration, and rating greater than 5 to check 422.
8. Run `DELETE /movies/{movie_id}` with ID `1`.
9. Try GET, PUT, and DELETE with a nonexistent ID to check 404.

## 12. Implementation notes

- Every movie operation reads from or writes to SQLite.
- `movie_id` is the primary key.
- SQL values are passed using placeholders (`?`).
- Sorting accepts only the two permitted columns and two permitted directions.
- Database connections are closed after each operation.
- The database table is initialized at application startup.
"# Movie-Collection-API" 
