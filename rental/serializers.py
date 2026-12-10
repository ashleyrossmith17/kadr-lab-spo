from rest_framework import serializers
from .models import Booking,Event

class EventSerializer(serializers.ModelSerializer):
    actor = serializers.ReadOnlyField(source='actor.username')
    class Meta:
        model = Event
        fields = ['action','actor','at']

class BookingSerializer(serializers.ModelSerializer):
    equipment = serializers.ReadOnlyField(source='gear.name')
    category = serializers.ReadOnlyField(source='gear.category.name')
    free = serializers.ReadOnlyField(source='gear.free')
    events = EventSerializer(many=True,read_only=True)
    qty = serializers.IntegerField(min_value=1)
    class Meta:
        model = Booking
        fields = ['id','title','gear','equipment','category','free','qty','status','note','created','events']
    def validate_title(self,value):
        if len(value.strip()) < 4:
            raise serializers.ValidationError('Название должно содержать минимум 4 символа.')
        return value
    def validate(self,data):
        if self.instance is None:
            if data.get('status','new') != 'new':
                raise serializers.ValidationError('Заявка должна начинаться со статуса «Новая».')
        else:
            if 'status' in data and len(data)>1:
                raise serializers.ValidationError('Измените статус отдельным запросом.')
            if self.instance.status!='new' and set(data)-{'status','note'}:
                raise serializers.ValidationError('После резерва можно менять только заметку.')
            if not data:
                raise serializers.ValidationError('Нет данных для изменения.')
        return data
