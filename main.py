# to run: fastapi dev main.py
# or uvicorn main:app --reload

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
import json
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


app = FastAPI()


def load_data():
    with open("patients.json", "r") as file:
        data = json.load(file)
    return data


def save_data(data):
    with open("patients.json", "w") as file:
        json.dump(data, file, indent=4)


@app.get("/")
def hello():
    return {"message": "Patient Management System API is running."}


@app.get("/about")
def about():
    return {
        "message": "Fully functinal Patient Management System API built with FastAPI."
    }


@app.get("/view")
def view():
    data = load_data()
    return data


# QUERY PARAMETERS
@app.get("/patient/sort")
def sort_patients(
    sort_by: str = Query(..., description="Field to sort by (height,weight and bmi)"),
    order: str = Query("asc", description="Order of sorting (asc or desc)"),
):
    valid_fields = ["height", "weight", "bmi"]
    if sort_by not in valid_fields:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid sort field. Valid fields are: {', '.join(valid_fields)}",
        )

    if order not in ["asc", "desc"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid order. Valid options are: asc, desc",
        )

    data = load_data()
    sorted_data = sorted(
        data.values(), key=lambda x: x[sort_by], reverse=(order == "desc")
    )
    return sorted_data


# PATH PARAMETERS
@app.get("/patient/{patient_id}")
def view_patient(patient_id: str):
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    # return {"error": "Patient not found."}
    raise HTTPException(status_code=404, detail="Patient not found.")


@app.post("/patient/add")
def add_patient(patient: Patient):
    data = load_data()

    if patient.id in data:
        raise HTTPException(
            status_code=400, detail="Patient with this ID already exists."
        )

    data[patient.id] = patient.model_dump(exclude=[id])
    save_data(data)

    return JSONResponse(
        status_code=201, content={"message": "Patient added successfully."}
    )


@app.put("/patient/update/{patient_id}")
def update_patient(patient_id: str, patient_update: PatientUpdate):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found.")

    existing_patient = data[patient_id]

    patient_update_new_dict = patient_update.model_dump(exclude_unset=True)

    for key, value in patient_update_new_dict.items():
        existing_patient[key] = value

    existing_patient["id"] = patient_id
    patient_pydantic_obj = Patient(**existing_patient)

    existing_patient = patient_pydantic_obj.model_dump(exclude="id")

    data[patient_id] = existing_patient

    save_data(data)

    return JSONResponse(
        status_code=200, content={"message": "Patient updated successfully."}
    )


@app.delete("/patient/delete/{patient_id}")
def delete_patient(patient_id: str):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found.")

    del data[patient_id]
    save_data(data)

    return JSONResponse(
        status_code=200, content={"message": "Patient deleted successfully."}
    )
