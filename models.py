from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional


class Patient(BaseModel):
    id: Annotated[str, Field(description="Unique identifier for the patient")]
    name: Annotated[str, Field(..., description="Name of the patient")]
    city: Annotated[str, Field(..., description="City of the patient")]
    age: Annotated[int, Field(..., description="Age of the patient", gt=0, lt=120)]
    gender: Annotated[
        Literal["male", "female", "other"],
        Field(..., description="Gender of the patient"),
    ]
    height: Annotated[
        float, Field(..., description="Height of the patient in meters", gt=0)
    ]
    weight: Annotated[
        float, Field(..., description="Weight of the patient in kg", gt=0)
    ]

    @computed_field
    def bmii(self) -> float:
        return round(self.weight / (self.height**2), 2)

    @computed_field
    def verdict(self) -> str:
        if self.bmii < 18.5:
            return "Underweight"
        elif 18.5 <= self.bmii < 25:
            return "Normal weight"
        elif 25 <= self.bmii < 30:
            return "Overweight"
        else:
            return "Obese"


class PatientUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]
    city: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None, gt=0)]
    gender: Annotated[Optional[Literal["male", "female"]], Field(default=None)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]
