from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


MovieGenre = Literal["action", "comedy", "drama", "thriller"]


class MovieCreate(BaseModel):
    """Request body for creating a movie. All fields are required."""

    model_config = ConfigDict(extra="forbid")

    movie_id: int = Field(gt=0, description="Unique movie ID supplied by the client.")
    title: str = Field(min_length=1)
    director: str = Field(min_length=1)
    genre: MovieGenre
    duration: int = Field(gt=0, description="Movie duration in minutes.")
    rating: float = Field(ge=0, le=5, description="Movie rating from 0 to 5.")


class MovieUpdate(BaseModel):
    """Request body for updating a movie. ID is supplied in the URL."""

    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1)
    director: str = Field(min_length=1)
    genre: MovieGenre
    duration: int = Field(gt=0)
    rating: float = Field(ge=0, le=5)


class MovieResponse(BaseModel):
    """Movie object returned by the API."""

    movie_id: int
    title: str
    director: str
    genre: MovieGenre
    duration: int
    rating: float
