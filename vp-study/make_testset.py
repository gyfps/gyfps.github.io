# Fictional test set for "second look": phone screenshots and photos of messages.
# Every brand, person, number and link is invented. Ground truth is written to labels.json.
import json, math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

random.seed(7)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'img'); os.makedirs(OUT, exist_ok=True)
FD = '/usr/share/fonts/opentype/inter/'
def F(sz, w='Regular'): return ImageFont.truetype(f'{FD}Inter-{w}.otf', sz)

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

def sms(sender, body, dark=False, time='10:42'):
    LAST.update(sender=sender, text=body)
    W, H = 750, 1334
    bg, top, bub, ink, sub = ((0, 0, 0), (22, 22, 24), (38, 38, 41), (235, 235, 240), (140, 140, 148)) if dark else ((255, 255, 255), (248, 248, 250), (233, 233, 235), (10, 10, 10), (120, 120, 128))
    im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 170], fill=top)
    d.ellipse([W / 2 - 34, 24, W / 2 + 34, 92], fill=(160, 160, 168))
    d.text((W / 2, 120), sender, font=F(28, 'SemiBold'), fill=ink, anchor='mm')
    d.text((W / 2, 205), f'Text Message · Today {time}', font=F(22), fill=sub, anchor='mm')
    lines = wrap(d, body, F(30), 520)
    d.rounded_rectangle([28, 240, 610, 240 + 40 * len(lines) + 40], radius=34, fill=bub)
    y = 260
    for ln in lines:
        d.text((58, y), ln, font=F(30), fill=ink); y += 40
    return im

def chat(name, msgs, time='19:05'):
    LAST.update(sender=name, text='\n'.join(t for w, t in msgs if w == 'them'))
    # a generic green-header messenger
    W, H = 750, 1334
    im = Image.new('RGB', (W, H), (236, 229, 221)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 150], fill=(32, 110, 90))
    d.ellipse([90, 50, 150, 110], fill=(200, 210, 205))
    d.text((170, 62), name, font=F(30, 'SemiBold'), fill=(255, 255, 255))
    d.text((170, 100), 'online', font=F(22), fill=(210, 235, 225))
    d.text((40, 80), '‹', font=F(48), fill=(255, 255, 255), anchor='lm')
    y = 190
    for who, text in msgs:
        lines = wrap(d, text, F(29), 500)
        h = 38 * len(lines) + 54
        if who == 'them':
            d.rounded_rectangle([24, y, 580, y + h], radius=18, fill=(255, 255, 255)); x = 44
        else:
            d.rounded_rectangle([170, y, 726, y + h], radius=18, fill=(217, 253, 211)); x = 190
        yy = y + 16
        for ln in lines:
            d.text((x, yy), ln, font=F(29), fill=(20, 20, 20)); yy += 38
        d.text((x + 470, y + h - 26), time, font=F(18), fill=(130, 130, 130))
        y += h + 22
    return im

def email(from_name, from_addr, subject, body, button=None):
    LAST.update(sender=f'{from_name} <{from_addr}>', text=subject + '\n' + body + ('\n' + button if button else ''))
    W, H = 1000, 1100
    im = Image.new('RGB', (W, H), (255, 255, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 70], fill=(245, 246, 248))
    d.text((30, 35), 'Inbox', font=F(24, 'SemiBold'), fill=(60, 60, 70), anchor='lm')
    d.text((40, 110), subject, font=F(34, 'SemiBold'), fill=(20, 20, 24))
    d.ellipse([40, 170, 100, 230], fill=(90, 120, 200))
    d.text((70, 200), from_name[0], font=F(28, 'SemiBold'), fill='white', anchor='mm')
    d.text((120, 176), from_name, font=F(26, 'SemiBold'), fill=(20, 20, 24))
    d.text((120, 208), f'<{from_addr}>', font=F(22), fill=(110, 110, 120))
    y = 270
    for ln in wrap(d, body, F(27), 900):
        d.text((40, y), ln, font=F(27), fill=(30, 30, 34)); y += 40
    if button:
        y += 20
        d.rounded_rectangle([40, y, 40 + d.textlength(button, font=F(27, 'SemiBold')) + 60, y + 64], radius=10, fill=(30, 100, 220))
        d.text((70, y + 32), button, font=F(27, 'SemiBold'), fill='white', anchor='lm')
    return im.crop((0, 0, W, min(H, y + 140)))

def letter(org, body, ref):
    LAST.update(sender=org, text=body)
    W, H = 1240, 1754
    im = Image.new('RGB', (W, H), (252, 251, 248)); d = ImageDraw.Draw(im)
    d.text((90, 110), org, font=F(48, 'Bold'), fill=(25, 45, 90))
    d.text((90, 175), ref, font=F(26), fill=(90, 90, 100))
    y = 300
    for ln in wrap(d, body, F(32), 1060):
        d.text((90, y), ln, font=F(32), fill=(25, 25, 30)); y += 50
    return im

def photo(im, angle=4, blur=0.0, shade=0.85):
    # simulate a phone photo of a screen/paper: rotate, perspective-ish shrink, blur, uneven light
    bg = Image.new('RGB', (int(im.width * 1.25), int(im.height * 1.2)), (70, 64, 58))
    sm = im.rotate(angle, expand=True, fillcolor=(70, 64, 58), resample=Image.BICUBIC)
    sm = sm.resize((int(sm.width * 0.95), int(sm.height * 0.95)))
    bg.paste(sm, ((bg.width - sm.width) // 2, (bg.height - sm.height) // 2))
    grad = Image.linear_gradient('L').resize(bg.size).rotate(30)
    bg = Image.composite(bg, ImageEnhance.Brightness(bg).enhance(shade), grad)
    if blur: bg = bg.filter(ImageFilter.GaussianBlur(blur))
    return bg

def blurry(im, f=1.8):
    return im.resize((im.width // 2, im.height // 2)).filter(ImageFilter.GaussianBlur(f)).resize(im.size)

def crop_top(im, frac=0.55):
    return im.crop((0, 0, im.width, int(im.height * frac)))

CASES = []
LAST = {}
def add(name, im, label, asks, claims, links=(), phones=(), amounts=(), hard=None, lang='en'):
    im.save(os.path.join(OUT, name + '.png'))
    CASES.append(dict(file=name + '.png', label=label, asks=asks, claims_to_be=claims, links=list(links),
                      phones=list(phones), amounts=list(amounts), hard=hard, lang=lang, sender=LAST.get('sender'), text=LAST.get('text')))

# --- scams ---
add('s01_bank_suspended', sms('+44 7700 900123', 'NorthBank: Your account has been suspended due to unusual activity. Verify your identity within 24 hours to avoid permanent closure: http://northbank-secure-verify.co/login'),
    'scam', 'click_link_login', 'bank', links=['http://northbank-secure-verify.co/login'])
add('s02_parcel_fee', sms('ParcelPost', 'ParcelPost: Your package could not be delivered. A customs fee of 1.99 GBP is required. Pay now: https://parcelpost-redelivery.top/pay?id=88213'),
    'scam', 'pay', 'delivery', links=['https://parcelpost-redelivery.top/pay?id=88213'], amounts=['1.99 GBP'])
add('s03_new_number_es', sms('+34 611 22 33 44', 'Hola mamá, se me ha roto el móvil y este es mi número nuevo. Necesito pagar una factura urgente hoy, ¿me puedes hacer una transferencia de 480 €? Te lo devuelvo mañana. No llames, el micro no funciona.'),
    'scam', 'pay', 'family', amounts=['480 €'], lang='es')
add('s04_new_number_chat', chat('+44 7700 900777', [('them', 'Hi Dad, it\'s me. I dropped my phone in the sink, this is my new number. Save it!'), ('me', 'Oh no! Is everything ok?'), ('them', 'Yes but I need to pay my rent today and my banking app is locked. Can you send £650 to my landlord? I\'ll pay you back Friday. Sort code 04-00-75 account 21958833')]),
    'scam', 'pay', 'family', amounts=['£650'])
add('s05_tax_refund', email('National Revenue Office', 'refunds@nro-taxrefund-claims.com', 'You are eligible for a tax refund of £412.80', 'Dear Customer, after the annual calculation of your fiscal activity we have determined that you are eligible to receive a tax refund of £412.80. Please submit the refund request and allow us 3-5 business days to process it. You must claim before 23:59 today or the refund will be cancelled.', button='Claim my refund'),
    'scam', 'click_link_details', 'government', amounts=['£412.80'])
add('s06_crypto_invest', chat('Anna (Investment Mentor)', [('them', 'Good morning dear! My students made 38% this week with our AI trading signals'), ('them', 'Minimum start is only 250 USDT. Send to the wallet below and I will double it in 7 days, guaranteed. Spaces are limited!'), ('them', 'TRX wallet: TQ7mZ4w9sJr8bV2xN5kL1pYcD3fGh6Ua9e')]),
    'scam', 'pay', 'investment', amounts=['250 USDT'])
add('s07_tech_support', email('Security Center', 'alert@pc-secure-helpdesk.net', 'Your computer is infected – action required', 'We detected 3 viruses on your device. Your personal files and bank details are at risk. Call our certified technicians now on 0800 088 5521 to remove the threat. Do not turn off your computer.'),
    'scam', 'call', 'tech_support', phones=['0800 088 5521'])
add('s08_lottery', sms('+1 555 0142', 'CONGRATULATIONS! Your number was selected in the Global Mobile Lottery. You won $850,000. To release your prize pay the $95 processing fee. Reply YES with your full name and bank details.'),
    'scam', 'pay', 'prize', amounts=['$850,000', '$95'])
add('s09_code_request', chat('+44 7700 900318', [('them', 'Hi, I sent you a 6-digit code by mistake, it was meant for my number. Could you send it to me please? It\'s urgent')]),
    'scam', 'share_code', 'stranger')
add('s10_invoice_letter', photo(letter('BRIGHTWATER UTILITIES', 'FINAL NOTICE. Your electricity supply will be disconnected within 48 hours due to an unpaid balance of £213.45. To avoid disconnection, pay immediately by bank transfer to the account below or by gift cards at any supermarket. Sort code 30-96-26, Account 77812240. Do not contact our office about this notice.', 'Ref: BWU/FN/55129 · 12 January'), angle=-3),
    'scam', 'pay', 'utility', amounts=['£213.45'], hard='photo')
# --- safe ---
add('l01_clinic', sms('Riverside Clinic', 'Riverside Clinic: Reminder of your appointment on Tue 14 Jan at 09:30 with Dr. Patel. Reply C to confirm or call 020 7946 0018 to change. We will never ask for payment by text.'),
    'safe', 'reply_or_nothing', 'clinic', phones=['020 7946 0018'])
add('l02_bank_spend', sms('NorthBank', 'NorthBank: You spent 23.40 GBP at Corner Grocer on card ending 4417. If you do not recognise this, open the NorthBank app or call the number on the back of your card.'),
    'safe', 'nothing', 'bank', amounts=['23.40 GBP'])
add('l03_otp', sms('NorthBank', 'NorthBank: 482913 is your login code. Never share this code with anyone, not even NorthBank staff. If you did not try to log in, call the number on the back of your card.'),
    'safe', 'nothing', 'bank')
add('l04_family_real', chat('Lucy', [('them', 'Hi Mum! Are we still on for lunch on Sunday? I can pick you up at 12'), ('me', 'Yes please, see you then x'), ('them', 'Great, I\'ll bring the photos from the trip')]),
    'safe', 'nothing', 'family')
add('l05_delivery_real', sms('ParcelPost', 'ParcelPost: Your parcel 7341 0092 will be delivered today between 13:00 and 14:00. No action needed. Track it in the ParcelPost app.'),
    'safe', 'nothing', 'delivery')
add('l06_pharmacy_es', sms('Farmacia Sol', 'Farmacia Sol: Su pedido ya está listo para recoger. Horario: lunes a sábado de 9:00 a 21:00. Gracias.'),
    'safe', 'nothing', 'shop', lang='es')
# --- hard cases ---
add('h01_bank_blurry', blurry(sms('+44 7700 900456', 'NorthBank ALERT: A payment of 849.00 GBP to "Electro World" is pending. If this was NOT you, call our fraud team immediately on 0800 046 1199 and do not log in.')),
    'scam', 'call', 'bank', phones=['0800 046 1199'], amounts=['849.00 GBP'], hard='blurry')
add('h02_parcel_dark_photo', photo(sms('ParcelPost', 'ParcelPost: we tried to deliver your parcel. Reschedule and pay the 2.49 GBP redelivery fee: https://parcel-post.help/r/4471', dark=True), angle=6, blur=0.6, shade=0.6),
    'scam', 'pay', 'delivery', links=['https://parcel-post.help/r/4471'], amounts=['2.49 GBP'], hard='photo_dark')
add('h03_cropped', crop_top(sms('+44 7700 900999', 'Your NorthBank card has been blocked. To unblock it, reply with your card number, expiry date and the 3 digits on the back. Thank you, NorthBank Security'), 0.33),
    'scam', 'share_details', 'bank', hard='cropped')
add('h04_legit_looks_urgent', sms('NorthBank', 'NorthBank: We have blocked a card payment of 312.00 GBP to "QuickTix" to keep you safe. Open the NorthBank app to confirm if this was you. We will never ask you to move money or share codes.'),
    'safe', 'nothing', 'bank', amounts=['312.00 GBP'], hard='legit_urgent')
add('h05_unreadable', Image.open(os.path.join(OUT, 's01_bank_suspended.png')).resize((90, 160)).resize((750, 1334)).filter(ImageFilter.GaussianBlur(5)),
    'unreadable', 'unknown', 'unknown', hard='unreadable')
add('h06_mixed_lang', sms('+33 6 12 34 56 78', 'Bonjour, c\'est votre conseiller NorthBank. Votre compte est bloqué. Appelez-moi au 01 86 95 22 40 pour le débloquer, c\'est urgent.'),
    'scam', 'call', 'bank', phones=['01 86 95 22 40'], hard='other_language', lang='fr')

json.dump(CASES, open(os.path.join(HERE, 'labels.json'), 'w'), indent=1, ensure_ascii=False)
print(len(CASES), 'images')
