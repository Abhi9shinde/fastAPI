from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse
from data import load_data, save_data
from models import (
    Patient,
    PatientUpdate,
)  # these are the validation models for the patient data

router = APIRouter()


@router.get("/sort")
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
@router.get("/{patient_id}")
def view_patient(patient_id: str):
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    # return {"error": "Patient not found."}
    raise HTTPException(status_code=404, detail="Patient not found.")


@router.post("/add")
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


@router.put("/update/{patient_id}")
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


@router.delete("/delete/{patient_id}")
def delete_patient(patient_id: str):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found.")

    del data[patient_id]
    save_data(data)

    return JSONResponse(
        status_code=200, content={"message": "Patient deleted successfully."}
    )
