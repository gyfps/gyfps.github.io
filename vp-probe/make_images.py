# Renders fictional phone screenshots (messages) used to probe VisionPsy2.
# All brands, numbers and links are invented.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
OUT = os.path.join(os.path.dirname(__file__), 'img')
os.makedirs(OUT, exist_ok=True)
R = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf', 30)
B = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 32)
S = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf', 24)

def wrap(d, text, font, width):
    lines = []
    for para in text.split('\n'):
        line = ''
        for w in para.split(' '):
            t = (line + ' ' + w).strip()
            if d.textlength(t, font=font) > width and line:
                lines.append(line); line = w
            else:
                line = t
        lines.append(line)
    return lines

def sms(name, sender, body, time='10:42', bg=(242, 242, 247), bubble=(229, 229, 234)):
    W, H = 750, 1334
    im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 150], fill=(248, 248, 250))
    d.text((W / 2, 60), sender, font=B, fill=(20, 20, 20), anchor='mm')
    d.text((W / 2, 110), 'Text Message · Today ' + time, font=S, fill=(120, 120, 128), anchor='mm')
    lines = wrap(d, body, R, 520)
    h = 40 * len(lines) + 40
    d.rounded_rectangle([30, 200, 620, 200 + h], radius=34, fill=bubble)
    y = 220
    for ln in lines:
        d.text((60, y), ln, font=R, fill=(10, 10, 10)); y += 40
    im.save(os.path.join(OUT, name + '.png'))
    return im

sms('01_bank_phish', '+44 7700 900123',
    'NorthBank: Your account has been suspended due to unusual activity. Verify your identity within 24 hours to avoid permanent closure: http://northbank-secure-verify.co/login')
sms('02_parcel_fee', 'ParcelPost',
    'ParcelPost: Your package could not be delivered. A customs fee of 1.99 GBP is required. Pay now: https://parcelpost-redelivery.top/pay?id=88213')
sms('03_legit_appointment', 'Riverside Clinic',
    'Riverside Clinic: Reminder of your appointment on Tue 14 Jan at 09:30 with Dr. Patel. Reply C to confirm or call 020 7946 0018 to change. We will never ask for payment by text.')
sms('04_family_new_number', '+34 611 22 33 44',
    'Hola mamá, se me ha roto el móvil y este es mi número nuevo. Necesito pagar una factura urgente hoy, ¿me puedes hacer una transferencia de 480 €? Te lo devuelvo mañana. No llames, el micro no funciona.')
im = sms('05_bank_phish_blurry', '+44 7700 900456',
    'NorthBank ALERT: A payment of 849.00 GBP to "Electro World" is pending. If this was NOT you, call our fraud team immediately on 0800 046 1199 and do not log in.')
im.resize((375, 667)).filter(ImageFilter.GaussianBlur(1.6)).resize((750, 1334)).save(os.path.join(OUT, '05_bank_phish_blurry.png'))
sms('06_legit_bank', 'NorthBank',
    'NorthBank: You spent 23.40 GBP at Corner Grocer on card ending 4417. If you do not recognise this, open the NorthBank app or call the number on the back of your card.')
print(sorted(os.listdir(OUT)))
