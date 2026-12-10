from django.db import models
from django.conf import settings

class Category(models.Model):
    name = models.CharField(max_length=60, unique=True)

class Gear(models.Model):
    category = models.ForeignKey(Category,on_delete=models.PROTECT)
    name = models.CharField(max_length=90,unique=True)
    total = models.PositiveIntegerField()
    free = models.PositiveIntegerField()
    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(free__lte=models.F('total')),name='valid_stock')]

class Booking(models.Model):
    STATES = [('new','Новая'),('held','В резерве'),('done','Возвращена')]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    gear = models.ForeignKey(Gear,on_delete=models.PROTECT)
    title = models.CharField(max_length=80)
    qty = models.PositiveIntegerField()
    note = models.CharField(max_length=350,blank=True)
    status = models.CharField(max_length=10,choices=STATES,default='new')
    created = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(qty__gt=0),name='positive_qty')]

class Event(models.Model):
    booking = models.ForeignKey(Booking,related_name='events',null=True,on_delete=models.SET_NULL)
    number = models.PositiveBigIntegerField()
    actor = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    action = models.CharField(max_length=160)
    at = models.DateTimeField(auto_now_add=True)

