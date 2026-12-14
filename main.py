from contextlib import asynccontextmanager
import sqlite3
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Path as PathParam, Query, status

from database import get_connection, initialize_database
from models import MovieCreate, MovieResponse, MovieUpdate


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create the SQLite table when the application starts."""
    initialize_database()
    yield


app = FastAPI(
    title="Movie Collection API",
    description=(
        "PHITRON Module 8 — Assignment 01. "
        "A CRUD API using FastAPI, Pydantic validation, and SQLite."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", tags=["Home"])
def home():
    return {"message": "Welcome to the Movie Collection API"}


@app.get(
    "/movies",
    response_model=list[MovieResponse],
    status_code=status.HTTP_200_OK,
    tags=["Movies"],
)
def get_all_movies():
    """Return all movies stored in SQLite."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT movie_id, title, director, genre, duration, rating
            FROM movies
            ORDER BY movie_id
            """
        ).fetchall()

    return [dict(row) for row in rows]


# Keep /movies/sort before /movies/{movie_id}, so "sort" is not
# interpreted as a movie_id.
@app.get(
    "/movies/sort",
    response_model=list[MovieResponse],
    status_code=status.HTTP_200_OK,
    tags=["Movies"],
)
def sort_movies(
    sort_by: Annotated[
        Literal["duration", "rating"],
        Query(description="Field used to sort movies."),
    ] = "rating",
    order: Annotated[
        Literal["asc", "desc"],
        Query(description="Sorting direction."),
    ] = "desc",
):
    """Return movies sorted by duration or rating."""
    # Literal validation restricts these values to a safe allowlist.
    sort_column = {"duration": "duration", "rating": "rating"}[sort_by]
    sort_direction = {"asc": "ASC", "desc": "DESC"}[order]

    with get_connection() as connection:
        rows = connection.execute(
            f"""
            SELECT movie_id, title, director, genre, duration, rating
            FROM movies
            ORDER BY {sort_column} {sort_direction}, movie_id ASC
            """
        ).fetchall()

    return [dict(row) for row in rows]


@app.get(
    "/movies/{movie_id}",
    response_model=MovieResponse,
    status_code=status.HTTP_200_OK,
    tags=["Movies"],
)
def get_movie(
    movie_id: Annotated[int, PathParam(gt=0, description="The movie's ID.")],
):
    """Return one movie by its ID."""
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT movie_id, title, director, genre, duration, rating
            FROM movies
            WHERE movie_id = ?
            """,
            (movie_id,),
        ).fetchone()

    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Movie with ID {movie_id} was not found.",
        )

    return dict(row)


@app.post(
    "/create_movies",
    response_model=MovieResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Movies"],
)
def create_movie(movie: MovieCreate):
    """Create a movie after Pydantic validates the request body."""
    movie_data = movie.model_dump()

    try:
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO movies
                    (movie_id, title, director, genre, duration, rating)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    movie_data["movie_id"],
                    movie_data["title"],
                    movie_data["director"],
                    movie_data["genre"],
                    movie_data["duration"],
                    movie_data["rating"],
                ),
            )
    except sqlite3.IntegrityError as error:
        # movie_id is the table's primary key, so a duplicate ID is rejected.
        if "UNIQUE constraint failed" in str(error) or "PRIMARY KEY" in str(error):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"A movie with ID {movie.movie_id} already exists.",
            ) from error
        # Do not hide an unexpected database integrity problem.
        raise

    return movie_data


@app.put(
    "/movies/{movie_id}",
    response_model=MovieResponse,
    status_code=status.HTTP_200_OK,
    tags=["Movies"],
)
def update_movie(
    movie_id: Annotated[int, PathParam(gt=0, description="The movie's ID.")],
    movie: MovieUpdate,
):
    """Update all editable fields of an existing movie."""
    movie_data = movie.model_dump()

    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE movies
            SET title = ?, director = ?, genre = ?, duration = ?, rating = ?
            WHERE movie_id = ?
            """,
            (
                movie_data["title"],
                movie_data["director"],
                movie_data["genre"],
                movie_data["duration"],
                movie_data["rating"],
                movie_id,
            ),
        )

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Movie with ID {movie_id} was not found.",
            )

        updated_row = connection.execute(
            """
            SELECT movie_id, title, director, genre, duration, rating
            FROM movies
            WHERE movie_id = ?
            """,
            (movie_id,),
        ).fetchone()

    return dict(updated_row)


@app.delete(
    "/movies/{movie_id}",
    status_code=status.HTTP_200_OK,
    tags=["Movies"],
)
def delete_movie(
    movie_id: Annotated[int, PathParam(gt=0, description="The movie's ID.")],
):
    """Delete a movie by its ID."""
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM movies WHERE movie_id = ?",
            (movie_id,),
        )

    if cursor.rowcount == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Movie with ID {movie_id} was not found.",
        )

    return {"message": f"Movie with ID {movie_id} was deleted successfully."}
