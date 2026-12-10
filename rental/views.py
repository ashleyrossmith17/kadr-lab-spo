from django.db import transaction, DatabaseError
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.http import JsonResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from .models import Category,Gear,Booking,Event
from .serializers import BookingSerializer

def signup(request):
    form=UserCreationForm(request.POST or None)
    if request.method=='POST' and form.is_valid():
        form.save()
        return redirect('/login/')
    return render(request,'login.html',{'form':form,'signup':True})

@login_required
def page(request,section):
    mine=Booking.objects.filter(owner=request.user)
    return render(request,section+'.html',dict(section=section,gear=Gear.objects.select_related('category').order_by('name'),
        active=mine.filter(status='held').count(),count=mine.count(),
        history=Event.objects.filter(actor=request.user).order_by('-id')[:60]))

def health(request):
    try:
        Category.objects.exists()
        return JsonResponse({'status':'ok'})
    except DatabaseError:
        return JsonResponse({'status':'unavailable'},status=503)

@api_view(['GET'])
def categories(request):
    return Response(list(Category.objects.order_by('name').values('id','name')))

@api_view(['GET'])
def gear(request):
    return Response(list(Gear.objects.order_by('name').values('id','name','category_id','free','total')))

def record(obj,action):
    Event.objects.create(booking=obj,number=obj.pk,actor=obj.owner,action=action)

@api_view(['GET','POST'])
def bookings(request):
    if request.method=='POST':
        serializer=BookingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            obj=serializer.save(owner=request.user)
            record(obj,'Создана заявка «'+obj.title+'»')
            return Response(BookingSerializer(obj).data,status=201)
    p=request.query_params
    order=p.get('ordering','-id')
    if order not in ['id','-id','title','-title','qty','-qty']:
        raise ValidationError('Нет такого порядка сортировки.')
    rows=Booking.objects.filter(owner=request.user).select_related('gear__category').prefetch_related('events__actor')
    if p.get('search'):
        rows=rows.filter(Q(title__icontains=p['search'])|Q(gear__name__icontains=p['search']))
    if p.get('status'):
        rows=rows.filter(status=p['status'])
    if p.get('category'):
        if not p['category'].isdigit():
            raise ValidationError('Неверная категория.')
        rows=rows.filter(gear__category_id=p['category'])
    return Response(BookingSerializer(rows.order_by(order,'id'),many=True).data)

@api_view(['GET','PATCH','DELETE'])
@transaction.atomic
def detail(request,pk):
    rows=Booking.objects.filter(owner=request.user)
    if request.method!='GET':
        rows=rows.select_for_update()
    obj=get_object_or_404(rows,pk=pk)
    if request.method=='DELETE':
        if obj.status=='held':
            raise ValidationError('Сначала верните технику.')
        record(obj,'Удалена заявка «'+obj.title+'»')
        obj.delete()
        return Response(status=204)
    if request.method=='PATCH':
        ser=BookingSerializer(obj,data=request.data,partial=True)
        ser.is_valid(raise_exception=True)
        state=ser.validated_data.get('status')
        action='Изменены данные заявки'
        if state:
            if (obj.status,state) not in [('new','held'),('held','done')]:
                raise ValidationError('Переход запрещён. Сначала резерв, затем возврат.')
            item=Gear.objects.select_for_update().get(pk=obj.gear_id)
            before=item.free
            if state=='held' and item.free<obj.qty:
                raise ValidationError(f'Недостаточно техники. Свободно: {item.free}.')
            item.free+=obj.qty if state=='done' else -obj.qty
            item.save(update_fields=['free'])
            obj.gear=item
            action=f'{dict(Booking.STATES)[state]} · свободно {before} → {item.free}'
        obj=ser.save()
        record(obj,action)
    return Response(BookingSerializer(obj).data)
