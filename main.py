# to run: fastapi dev main.py
# or uvicorn main:app --reload

from fastapi import FastAPI
from data import load_data
from routers import patients

app = FastAPI()

# Include the patients router with a prefix and tags like routers and controller in node that we used
app.include_router(patients.router, prefix="/patient", tags=["Patients"])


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
