from fastapi import FastAPI, HTTPException, Query
import json

app = FastAPI()


def load_data():
    with open("patients.json", "r") as file:
        data = json.load(file)
    return data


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
