from unittest.mock import patch
from django.contrib.auth.models import User
from rest_framework.test import APITestCase,APIClient
from .models import Category,Gear,Booking,Event

class RentalTests(APITestCase):
    url='/api/bookings/'
    def setUp(self):
        self.user=User.objects.create_user('operator')
        self.client.force_login(self.user)
        self.cat=Category.objects.create(name='Камеры')
        self.g=Gear.objects.create(name='Sony',category=self.cat,free=3,total=3)
        self.data={'title':'Интервью','qty':2,'gear':self.g.pk}
        self.b=Booking.objects.create(owner=self.user,**dict(self.data,gear=self.g))
        self.link=f'{self.url}{self.b.pk}/'

    def state(self):
        self.b.refresh_from_db()
        self.g.refresh_from_db()
        return self.b.status,self.g.free,self.b.events.count()

    def change(self,s):
        return self.client.patch(self.link,{'status':s},format='json')

    def test_creation(self):
        r=self.client.post(self.url,self.data,format='json')
        self.assertEqual(r.status_code,201)
        self.assertEqual(len(r.data['events']),1)
        self.assertEqual(r.data['events'][0]['actor'],'operator')

    def test_short(self):
        self.assertEqual(self.client.post(self.url,dict(self.data,title='аб')).status_code,400)
        self.assertEqual(Booking.objects.count(),1)

    def test_zero(self):
        self.assertEqual(self.client.patch(self.link,{'qty':0}).status_code,400)

    def test_edit(self):
        self.client.patch(self.link,{'note':'Площадка 2'})
        self.assertEqual(self.client.get(self.link).data['note'],'Площадка 2')

    def test_cycle(self):
        self.assertEqual(self.change('held').status_code,200)
        self.assertEqual(self.state(),('held',1,1))
        self.assertEqual(self.change('done').status_code,200)
        self.assertEqual(self.state(),('done',3,2))
        self.assertEqual(self.change('held').status_code,400)

    def test_skip(self):
        self.assertEqual(self.change('done').status_code,400)
        self.assertEqual(self.state(),('new',3,0))

    def test_insufficient(self):
        self.client.patch(self.link,{'qty':4})
        self.assertEqual(self.change('held').status_code,400)
        self.assertEqual(self.state(),('new',3,1))

    def test_delete_held(self):
        self.change('held')
        self.assertEqual(self.client.delete(self.link).status_code,400)
        self.assertEqual(self.state(),('held',1,1))

    def test_delete(self):
        self.assertEqual(self.client.delete(self.link).status_code,204)
        self.assertEqual(self.client.get(self.link).status_code,404)
        self.assertEqual(Event.objects.get().number,self.b.pk)

    def test_other(self):
        self.client.force_login(User.objects.create_user('other'))
        self.assertEqual(self.client.get(self.url).data,[])
        for r in [self.client.get(self.link),self.change('held'),self.client.delete(self.link)]:
            self.assertEqual(r.status_code,404)
        self.assertEqual(self.state(),('new',3,0))

    def test_rollback(self):
        before=self.state()
        print('BEFORE (status, free, events):',before)
        def fail(*args):
            print('INSIDE transaction:',self.state())
            raise RuntimeError('test rollback')
        with patch('rental.views.record',side_effect=fail):
            with self.assertRaises(RuntimeError):
                self.change('held')
        print('AFTER rollback:',self.state())
        self.assertEqual(self.state(),before)

    def test_filters(self):
        self.client.post(self.url,dict(self.data,qty=1))
        args={'category':self.cat.pk,'status':'new','search':'Интер','ordering':'qty'}
        self.assertEqual([x['qty'] for x in self.client.get(self.url,args).data],[1,2])
        self.assertEqual([x['qty'] for x in self.client.get(self.url,dict(args,ordering='-qty')).data],[2,1])
        self.assertEqual(self.client.get(self.url,dict(args,status='held')).data,[])

    def test_csrf(self):
        c=APIClient(enforce_csrf_checks=True)
        c.force_login(self.user)
        self.assertEqual(c.patch(self.link,{'note':'x'}).status_code,403)
        c.get('/')
        self.assertEqual(c.patch(self.link,{'note':'x'},HTTP_X_CSRFTOKEN=c.cookies['csrftoken'].value).status_code,200)

    def test_anonymous(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code,403)

    def test_mixed_change(self):
        self.assertEqual(self.client.patch(self.link,{'status':'held','qty':1}).status_code,400)
        self.assertEqual(self.state(),('new',3,0))

    def test_health(self):
        self.assertEqual(self.client.get('/healthz/').json(),{'status':'ok'})

