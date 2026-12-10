from django.core.management.base import BaseCommand
from rental.models import Category,Gear

class Command(BaseCommand):
    def handle(self,*args,**options):
        for name,items in {'Камеры':[('Sony A6400',3),('Canon EOS R',2)],'Звук':[('Zoom H5',4),('Rode Wireless GO',3)],'Свет':[('Aputure MC',6),('Godox SL60W',2)],'Опоры':[('Manfrotto Befree',5)]}.items():
            cat,_=Category.objects.get_or_create(name=name)
            for title,n in items:
                Gear.objects.get_or_create(name=title,defaults=dict(category=cat,total=n,free=n))
        self.stdout.write(f'Categories: {Category.objects.count()}, gear: {Gear.objects.count()}')
