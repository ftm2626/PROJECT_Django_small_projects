from django.db import models

# Create your models here.
class Trip(models.Model):
    trip_code=models.CharField(max_length=32, unique=True)
    driver_name=models.CharField(max_length=100)
    status = models.CharField(max_length=20,default='scheduled')
    created_at=models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.trip_code
    
    