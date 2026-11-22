from pydantic import BaseModel, EmailStr, AnyUrl, Field
from typing import List, Dict, Optional, Annotated


class Patient(BaseModel):
    name: Annotated[
        str, Field(min_length=1, max_length=100)
    ]  # Name must be between 1 and 100 characters
    age: int
    # email: EmailStr
    # linkedInURL: AnyUrl  # To validate a URl
    weight: float = Field(
        gt=0, description="Weight must be a positive number"
    )  # Weight must be a positive number
    married: Optional[bool] = None
    allergies: List[str]
    contacts: Dict[str, str]


def insert_patient(patient: Patient):
    # Here you can implement the logic to insert the patient into your data store
    # For demonstration, we'll just return the patient data
    print(patient.name)
    print(patient.age)
    return {"message": "Patient inserted successfully"}


patient_info = {
    "name": "Abhinav",
    "age": 30,
    "weight": -70.5,
    "married": True,
    "allergies": ["pollen", "dust"],
    "contacts": {"phone": "1234567890"},
}

patient1 = Patient(**patient_info)
insert_patient(patient1)
