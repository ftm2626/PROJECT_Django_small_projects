from datetime import datetime
from ninja import NinjaAPI,Schema
from .models import Trip   
from django.db import IntegrityError
from django.shortcuts import get_object_or_404

api = NinjaAPI()

class TripIn(Schema):
    trip_code:str
    driver_name:str
    status:str = "scheduled"


class TripPatchIn(Schema):
    trip_code:str
    driver_name:str
    status:str = "scheduled"
    
class TripOut(Schema):
    id:int
    trip_code:str  
    driver_name:str
    status:str
    created_at:datetime

class ErrorOut(Schema):
    detail: str
    
@api.post("/trips",response={201:TripOut,409:ErrorOut})
def create_trip(request,payload:TripIn):
    try:
        trip=Trip.objects.create(**payload.model_dump())
    except IntegrityError:
        return 409,{"detail":f"Trip code '{payload.trip_code}' already exists."}
    return 201,trip

@api.get("/trips",response=list[TripOut])
def list_trips(request):
    trips=Trip.objects.all()
    return trips


@api.get("/trip/{trip_id}",response=TripOut)
def get_trip(request, trip_id:int):
    return get_object_or_404(Trip, id=trip_id)


@api.patch("/trips/{trip_id}",response={200:TripOut,409:ErrorOut})
def update_trip(request, trip_id:int, payload:TripPatchIn):
    trip = get_object_or_404(Trip, id=trip_id)

    for attr, value in payload.model_dump(exclude_unset=True).items():
        setattr(trip,attr, value)
    try:
        trip.save()
    except IntegrityError:
        return 409, { "detail": f"Trip code '{payload.trip_code}' already exists." }
    return 200,trip


@api.delete("/trip/{trip_id}",response={204:None})
def delete_trip(request, trip_id:int):
    trip = get_object_or_404(trip,id=trip_id)
    trip.delete()
    return 204, None