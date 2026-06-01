from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, EmailStr, Field

app = FastAPI(title="System Rezerwacji Wizyt", version="1.0.0")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

class Address(BaseModel):
    city: str = Field(..., min_length=2)
    street: str = Field(..., min_length=3)
    postal_code: str = Field(..., pattern=r"^\d{2}-\d{3}$")

class ClientIn(BaseModel):
    first_name: str = Field(..., min_length=2)
    last_name: str = Field(..., min_length=2)
    email: EmailStr
    phone: str = Field(..., min_length=7)
    address: Address

class Client(ClientIn):
    id: int

class ServiceIn(BaseModel):
    name: str = Field(..., min_length=3)
    price: float = Field(..., gt=0)
    duration_minutes: int = Field(..., gt=0)

class Service(ServiceIn):
    id: int

class EmployeeIn(BaseModel):
    first_name: str = Field(..., min_length=2)
    last_name: str = Field(..., min_length=2)
    specialization: str = Field(..., min_length=3)

class Employee(EmployeeIn):
    id: int

class ReservationDetails(BaseModel):
    client_id: int
    service_id: int
    employee_id: int
    visit_datetime: datetime
    notes: Optional[str] = Field(default="", max_length=300)

class ReservationIn(BaseModel):
    details: ReservationDetails

class Reservation(BaseModel):
    id: int
    details: ReservationDetails
    status: str = "nowa"

clients: List[Client] = [
    Client(id=1, first_name="Anna", last_name="Nowak", email="anna.nowak@example.com", phone="500100200", address=Address(city="Warszawa", street="Prosta 10", postal_code="00-001"))
]
services: List[Service] = [
    Service(id=1, name="Konsultacja", price=120.0, duration_minutes=45),
    Service(id=2, name="Analiza dokumentów", price=180.0, duration_minutes=60)
]
employees: List[Employee] = [
    Employee(id=1, first_name="Jan", last_name="Kowalski", specialization="Doradca")
]
reservations: List[Reservation] = []

def next_id(items):
    return max([item.id for item in items], default=0) + 1

def exists(items, item_id: int):
    return any(item.id == item_id for item in items)

@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(
    request=request,
    name="index.html"
)

@app.get("/api/clients", response_model=List[Client])
def get_clients():
    return clients

@app.post("/api/clients", response_model=Client)
def create_client(client: ClientIn):
    new_client = Client(id=next_id(clients), **client.model_dump())
    clients.append(new_client)
    return new_client

@app.get("/api/services", response_model=List[Service])
def get_services():
    return services

@app.post("/api/services", response_model=Service)
def create_service(service: ServiceIn):
    new_service = Service(id=next_id(services), **service.model_dump())
    services.append(new_service)
    return new_service

@app.get("/api/employees", response_model=List[Employee])
def get_employees():
    return employees

@app.post("/api/employees", response_model=Employee)
def create_employee(employee: EmployeeIn):
    new_employee = Employee(id=next_id(employees), **employee.model_dump())
    employees.append(new_employee)
    return new_employee

@app.get("/api/reservations", response_model=List[Reservation])
def get_reservations():
    return reservations

@app.post("/api/reservations", response_model=Reservation)
def create_reservation(reservation: ReservationIn):
    d = reservation.details
    if not exists(clients, d.client_id):
        raise HTTPException(status_code=404, detail="Klient nie istnieje")
    if not exists(services, d.service_id):
        raise HTTPException(status_code=404, detail="Usługa nie istnieje")
    if not exists(employees, d.employee_id):
        raise HTTPException(status_code=404, detail="Pracownik nie istnieje")
    new_reservation = Reservation(id=next_id(reservations), details=d)
    reservations.append(new_reservation)
    return new_reservation

@app.put("/api/reservations/{reservation_id}/status", response_model=Reservation)
def update_reservation_status(reservation_id: int, status: str):
    for reservation in reservations:
        if reservation.id == reservation_id:
            reservation.status = status
            return reservation
    raise HTTPException(status_code=404, detail="Rezerwacja nie istnieje")

@app.delete("/api/reservations/{reservation_id}")
def delete_reservation(reservation_id: int):
    for reservation in reservations:
        if reservation.id == reservation_id:
            reservations.remove(reservation)
            return {"message": "Rezerwacja usunięta"}
    raise HTTPException(status_code=404, detail="Rezerwacja nie istnieje")

#test for git
