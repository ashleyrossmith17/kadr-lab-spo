from pathlib import Path
import secrets
f=Path('.env')
if not f.exists():
    f.write_text(Path('.env.example').read_text().replace('DJANGO_SECRET_KEY=', 'DJANGO_SECRET_KEY='+secrets.token_urlsafe(56)))
    print('Local .env created; key hidden')
else:
    print('Existing configuration preserved')
