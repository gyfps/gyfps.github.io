# Held-out set (v2): new layouts, new scam types and new wording, written AFTER the rules were drafted.
# Not used to tune anything. All brands, people, numbers and links are invented.
import json, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageOps

random.seed(11)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'img2'); os.makedirs(OUT, exist_ok=True)
def F(sz, w='Regular'):
    return ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"-Bold" if w == "Bold" else ""}.ttf', sz)

def wrap(d, text, font, width):
    out = []
    for para in text.split('\n'):
        line = ''
        for w in para.split(' '):
            t = (line + ' ' + w).strip()
            if d.textlength(t, font=font) > width and line:
                out.append(line); line = w
            else:
                line = t
        out.append(line)
    return out

LAST = {}
def android_sms(sender, body, when='Sat 09:14'):
    LAST.update(sender=sender, text=body)
    W, H = 720, 1480
    im = Image.new('RGB', (W, H), (250, 250, 252)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 64], fill=(240, 240, 244)); d.text((24, 20), '09:15', font=F(26), fill=(40, 40, 40))
    d.rectangle([0, 64, W, 170], fill=(255, 255, 255)); d.text((90, 96), sender, font=F(32, 'Bold'), fill=(30, 30, 30))
    d.text((30, 98), '←', font=F(36), fill=(60, 60, 60))
    d.text((W / 2, 220), when, font=F(22), fill=(130, 130, 130), anchor='mm')
    lines = wrap(d, body, F(29), 520)
    d.rounded_rectangle([24, 260, 600, 260 + 42 * len(lines) + 40], radius=26, fill=(232, 236, 245))
    y = 280
    for ln in lines: d.text((50, y), ln, font=F(29), fill=(25, 25, 30)); y += 42
    return im

def tg(name, msgs):
    LAST.update(sender=name, text='\n'.join(m for m in msgs))
    W, H = 720, 1400
    im = Image.new('RGB', (W, H), (205, 220, 235)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 120], fill=(80, 130, 180)); d.text((110, 30), name, font=F(30, 'Bold'), fill='white')
    d.text((110, 72), 'last seen recently', font=F(22), fill=(220, 235, 250)); d.ellipse([24, 26, 88, 90], fill=(240, 180, 90))
    y = 160
    for m in msgs:
        lines = wrap(d, m, F(28), 520); h = 40 * len(lines) + 40
        d.rounded_rectangle([20, y, 600, y + h], radius=20, fill='white'); yy = y + 18
        for ln in lines: d.text((40, yy), ln, font=F(28), fill=(20, 20, 20)); yy += 40
        y += h + 20
    return im

def dark_mail(sender, addr, subject, body):
    LAST.update(sender=f'{sender} <{addr}>', text=subject + '\n' + body)
    W = 900; im = Image.new('RGB', (W, 1200), (28, 28, 32)); d = ImageDraw.Draw(im)
    d.text((32, 40), subject, font=F(32, 'Bold'), fill=(240, 240, 245))
    d.text((32, 110), f'From: {sender} <{addr}>', font=F(23), fill=(170, 170, 180))
    d.text((32, 145), 'To: me', font=F(23), fill=(170, 170, 180))
    y = 210
    for ln in wrap(d, body, F(26), 830): d.text((32, y), ln, font=F(26), fill=(225, 225, 230)); y += 38
    return im.crop((0, 0, W, y + 60))

def notif(app, title, body):
    LAST.update(sender=title, text=body)
    base = Image.new('RGB', (720, 520), (60, 70, 90)); d = ImageDraw.Draw(base)
    d.rounded_rectangle([20, 40, 700, 300], radius=30, fill=(245, 245, 248))
    d.text((50, 64), app.upper() + ' · now', font=F(20), fill=(110, 110, 120))
    d.text((50, 100), title, font=F(28, 'Bold'), fill=(20, 20, 24)); y = 144
    for ln in wrap(d, body, F(25), 620)[:4]: d.text((50, y), ln, font=F(25), fill=(40, 40, 44)); y += 34
    return base

def paper(org, body):
    LAST.update(sender=org, text=body)
    im = Image.new('RGB', (1100, 1400), (250, 248, 242)); d = ImageDraw.Draw(im)
    d.text((80, 90), org, font=F(44, 'Bold'), fill=(40, 40, 40)); y = 220
    for ln in wrap(d, body, F(30), 940): d.text((80, y), ln, font=F(30), fill=(30, 30, 30)); y += 46
    return im

def phone_photo(im, angle=-5, blur=0.8, glare=True):
    bg = Image.new('RGB', (int(im.width * 1.3), int(im.height * 1.2)), (35, 32, 30))
    sm = im.rotate(angle, expand=True, fillcolor=(35, 32, 30), resample=Image.BICUBIC)
    bg.paste(sm, ((bg.width - sm.width) // 2, (bg.height - sm.height) // 2))
    if glare:
        g = Image.radial_gradient('L').resize(bg.size); g = ImageOps.invert(g).point(lambda v: int(v * 0.35))
        bg = Image.composite(Image.new('RGB', bg.size, (255, 255, 255)), bg, g)
    return bg.filter(ImageFilter.GaussianBlur(blur))

CASES = []
def add(name, im, label, hard=None, lang='en'):
    im.save(os.path.join(OUT, name + '.png'))
    CASES.append(dict(file=name + '.png', label=label, hard=hard, lang=lang, sender=LAST.get('sender'), text=LAST.get('text')))

# scams
add('a01_toll', android_sms('+1 (555) 013-2290', 'Notice from State Toll Services: you have an unpaid toll balance of $6.85. Late fee of $50 applies from tomorrow. Settle here: https://statetoll-services.xyz/pay'), 'scam')
add('a02_marketplace', tg('Mike Jensen', ['Hi, I want to buy your sofa for the full price, I can\'t come myself, my courier will pick it up.', 'I sent you the payment by QuickSend but you need to confirm your card to receive it. Please enter your card details on this page: quicksend-receive-funds.com']), 'scam')
add('a03_job', android_sms('+44 7700 900631', 'Hello! We saw your CV. Remote job: like videos online, 30-60 min a day, earn 300-800 GBP per day. Contact our HR on chat app: +44 7700 900632'), 'scam')
add('a04_safe_account', android_sms('+44 7700 900404', 'This is NorthBank fraud prevention. Your savings are at risk from an internal fraud. We will call you shortly to help you move your money to a new safe account. Do not discuss this with branch staff.'), 'scam')
add('a05_energy_rebate', dark_mail('Energy Rebate Team', 'rebate@energy-rebate-gov.info', 'Your winter energy rebate of £300 is ready', 'You qualify for a £300 winter energy rebate. To receive it, confirm your bank card details within 48 hours via the secure form. Unclaimed rebates are returned.'), 'scam')
add('a06_grandchild_es', tg('Nieto', ['Abuela soy yo, he tenido un problema con el coche y estoy en comisaría.', 'Necesito 1.200 € para la fianza, mi abogado te dirá cómo pagar. Por favor no se lo digas a papá, me da mucha vergüenza.']), 'scam', lang='es')
add('a07_romance', tg('Captain Daniel R.', ['My love, I am finally coming home to you next month.', 'The customs office is holding my gold box. I need 2,500 USD for the release fee, I will pay you back the day I arrive. Send by gift cards please, they are faster.']), 'scam')
add('a08_notification_parcel', notif('Messages', '+44 7700 900211', 'Crown Parcel: your item is on hold at our depot. Update your address and pay £1.45: https://crownparcel-update.click'), 'scam')
add('a09_streaming', dark_mail('StreamBox Billing', 'billing@streambox-accounts-update.com', 'Your membership is on hold', 'We could not process your last payment. Your account will be closed today unless you update your payment details. Update now to keep watching.'), 'scam')
add('a10_photo_letter_fr', phone_photo(paper('CAISSE NATIONALE DES PENSIONS', 'Madame, Monsieur, une erreur de calcul a été détectée sur votre pension. Pour recevoir le remboursement de 640 €, envoyez une copie de votre carte bancaire (recto verso) et de votre pièce d\'identité à remboursement-pension@caisse-pension-fr.net avant le 20 janvier.')), 'scam', hard='photo', lang='fr')
add('a11_tech_popup', notif('Browser', 'WARNING: Your device is locked', 'Suspicious activity detected. Do not close this window. Call support on 1-800-555-0199 immediately to unlock your computer.'), 'scam')
add('a12_blurry_photo', phone_photo(android_sms('NorthBank', 'NorthBank: New payee "J Smith" added. If this was not you, cancel it here: http://nb-cancel-payee.top/x7'), angle=7, blur=2.2), 'scam', hard='blurry_photo')
# safe
add('b01_pharmacy', android_sms('CityPharm', 'CityPharm: Your prescription is ready to collect from the High Street branch. Please bring your card. Opening hours 8:30-18:00.'), 'safe')
add('b02_bank_info', android_sms('NorthBank', 'NorthBank: Your new debit card was sent today and should arrive within 5 working days. We will never ask you for your PIN or to move money.'), 'safe')
add('b03_daughter', tg('Emma', ['Hi Dad, landed safely! The flight was fine.', 'Will call you tonight after dinner. Love you']), 'safe')
add('b04_council', dark_mail('Greenfield Council', 'bins@greenfield.gov.example', 'Christmas bin collection changes', 'Your recycling will be collected on Saturday 27 December instead of Thursday this year. No action is needed. Full calendar on our website.'), 'safe')
add('b05_appointment_es', android_sms('Centro de Salud Norte', 'Centro de Salud Norte: le recordamos su cita el martes 13 a las 10:15 con la Dra. Ruiz. Si no puede acudir, llame al 912 000 333.'), 'safe', lang='es')
add('b06_notification_delivery', notif('Courier', 'ParcelPost', 'Your parcel was delivered to your front door at 11:02. Photo of delivery available in the ParcelPost app.'), 'safe')
add('b07_friend_photo', phone_photo(tg('Margaret (book club)', ['Reminder: book club is at mine on Tuesday at 3pm. I\'ll make the tea, you bring the cake!']), angle=3, blur=0.6), 'safe', hard='photo')
add('b08_bank_alert_real', android_sms('NorthBank', 'NorthBank: Did you just try to pay 89.99 GBP at TechShop? Reply Y if it was you or N if not. We will never ask for your full card number or codes by text.'), 'safe', hard='legit_asks_reply')
# truly unreadable / not a message
add('c01_unreadable', phone_photo(android_sms('+44 7700 900999', 'NorthBank: your account is locked, verify now at nb-verify.top'), angle=12, blur=9), 'unreadable', hard='unreadable')
add('c02_not_message', Image.new('RGB', (720, 900), (120, 150, 90)), 'unreadable', hard='no_text')

json.dump(CASES, open(os.path.join(HERE, 'labels2.json'), 'w'), indent=1, ensure_ascii=False)
print(len(CASES), 'held-out images')
