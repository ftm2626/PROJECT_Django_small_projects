from datetime import datetime
from ninja import NinjaAPI,Schema
from .models import Trip, Breadcrumb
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
class BreadcrumbIn(Schema):
    latitude:float
    longitude:float
    speed : float = 0.0

class BreadcrumbOut(Schema):
    id:int 
    latitude:float
    longitude:float
    speed : float
    recorded_at:datetime

class TripReplayOut(TripOut):
    breadcrumbs:list[BreadcrumbOut]
    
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

@api.get("/trips/breadcrumbs",response=list[BreadcrumbOut])
def list_breadcrumb(request):
    breadcrumb = Breadcrumb.objects.all()
    return breadcrumb

@api.get("/trips/{trip_id}",response=TripOut)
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


@api.delete("/trips/{trip_id}",response={204:None})
def delete_trip(request, trip_id:int):
    trip = get_object_or_404(Trip,id=trip_id)
    trip.delete()
    return 204, None



@api.post("/trips/{trip_id}/breadcrumbs",response={201:BreadcrumbOut})
def add_breadcrumb(request,trip_id:int,payload:BreadcrumbIn):
    trip = get_object_or_404(Trip,id=trip_id)
    point = Breadcrumb.objects.create(trip=trip,**payload.model_dump())
    return 201, point


@api.get("/trips/{trip_id}/replay",response=TripReplayOut)
def get_trip_replay(request, trip_id:int):
    trip = get_object_or_404(Trip.objects.prefetch_related("breadcrumbs"),id = trip_id)
    return trip