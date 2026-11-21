from datetime import datetime
from ninja import NinjaAPI,Schema
from .models import Trip   

api = NinjaAPI()

class TripIn(Schema):
    trip_code:str
    driver_name:str
    status:str = "scheduled"
    
class TripOut(Schema):
    id:int
    trip_code:str  
    driver_name:str
    status:str
    created_at:datetime
    
@api.post("/trips",response={201:TripOut})
def create_trip(request,payload:TripIn):
    trip=Trip.objects.create(**payload.model_dump())
    return 201,trip

@api.get("/trips",response=list[TripOut])
def list_trips(request):
    trips=Trip.objects.all()
    return trips