from datetime import datetime
from ninja import NinjaAPI,Schema, Field
from .models import Trip, Breadcrumb
from django.db import IntegrityError
from django.shortcuts import get_object_or_404
from django.db.models import Count
from .utils import calculate_route_distance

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
    point_count: int = 0
    created_at:datetime

class ErrorOut(Schema):
    detail: str
class BreadcrumbIn(Schema):
    latitude:float=Field(...,ge=-90.0,le=90.0)
    longitude:float=Field(...,ge=-180.0,le=180.0)
    speed : float = Field(0.0,ge=0.0)

class BreadcrumbOut(Schema):
    id:int 
    latitude:float
    longitude:float
    speed : float
    recorded_at:datetime

# class TripReplayOut(TripOut):
#     breadcrumbs:list[BreadcrumbOut]


class GeoJsonLineString(Schema):
    type:str = "LineString"
    coordinates : list[list[float]]

class TripReplayOut(TripOut):
    max_speed: float
    total_distance_km: float
    geojson: GeoJsonLineString
    breadcrumbs: list[BreadcrumbOut]

    @staticmethod
    def resolve_point_count(obj):
        return len(obj.breadcrumbs.all())

    @staticmethod
    def resolve_max_speed(obj):
        points = obj.breadcrumbs.all()
        return max((p.speed for p in points), default=0.0)

    @staticmethod
    def resolve_total_distance_km(obj):
        return calculate_route_distance(list(obj.breadcrumbs.all()))

    @staticmethod
    def resolve_geojson(obj):
        # GeoJSON spec strictly requires [longitude, latitude] order (X, Y)
        coords = [[p.longitude, p.latitude] for p in obj.breadcrumbs.all()]
        return {"type": "LineString", "coordinates": coords}

    
@api.post("/trips",response={201:TripOut,409:ErrorOut})
def create_trip(request,payload:TripIn):
    try:
        trip=Trip.objects.create(**payload.model_dump())
    except IntegrityError:
        return 409,{"detail":f"Trip code '{payload.trip_code}' already exists."}
    return 201,trip

@api.get("/trips",response=list[TripOut])
def list_trips(request,status:str|None=None):
    queryset = Trip.objects.annotate(point_count=Count("breadcrumbs"))

    if status:
        queryset = queryset.filter(status=status)

    return queryset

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

@api.post("/trips/{trip_id}/breadcrumbs/batch",response={201:list[BreadcrumbOut]})
def add_breadcrumbs_batch(request, trip_id:int, payload:list[BreadcrumbIn]):
    trip = get_object_or_404(Trip, id = trip_id)

    points = [
        Breadcrumb(trip=trip,**item.model_dump())
        for item in payload
    ]

    created_points = Breadcrumb.objects.bulk_create(points)
    return 201 ,created_points


@api.get("/trips/{trip_id}/replay",response=TripReplayOut)
def get_trip_replay(request, trip_id:int):
    trip = get_object_or_404(Trip.objects.prefetch_related("breadcrumbs"),id = trip_id)
    return trip