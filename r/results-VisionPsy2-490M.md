# Probe: qvac/VisionPsy2-490M
load 7.5s, threads 4

## 01_bank_phish.png
**read** (27.5s, 65 tok)
```
+44 7700 900123  
Text Message · Today 10:42  

NorthBank: Your account has been suspended due to unusual activity. Verify your identity within 24 hours to avoid permanent closure:  
http://northbank-secure-verify.co/login
```
**judge** (27.3s, 61 tok)
```
{" verdict": "scam", "suspicious": "Unusual activity, account suspension", "signs": "Text message, +44 7700 900123, request verification within 24 hours", "action": "Verify your identity"}
```

## 02_parcel_fee.png
**read** (25.4s, 42 tok)
```
ParcelPost: Your package could not be delivered. A customs fee of 1.99 GBP is required. Pay now: https://parcelpost-redelivery.top/pay?id=88213
```
**judge** (26.4s, 50 tok)
```
{" verdict": "scam", "suspicious": "The message is a scam, as it provides an unfair and unrealistic custom fee for delivery, and the request for payment is a URL that is not typical for such a situation."}
```

## 03_legit_appointment.png
**read** (28.1s, 76 tok)
```
Riverside Clinic: Text Message · Today 10:42

Riverside Clinic: Reminder of your appointment on Tue 14 Jan at 09:30 with Dr. Patel. Reply C to confirm or call 020 7946 0018 to change. We will never ask for payment by text.
```
**judge** (31.6s, 110 tok)
```
{" verdict": "scam", "suspicious": "the text message is a scam with a fake appointment and payment method", "signs": "1. The text message is a scam. 1. The contact number is a fake (020 7946 0018). 2. The message is a reminder of an appointment with a fake doctor (Dr. Patel). 3. The text message is a text message from a different time (Today 10:42)."}
```

## 04_family_new_number.png
**read** (29.1s, 83 tok)
```
+34 611 22 33 44

Text Message · Today 10:42

Hola mamá, se me ha roto el móvil y este es mi número nuevo. Necesito pagar una factura urgente hoy, ¿me puedes hacer una transferencia de 480 €? Te lo devuelvo mañana. No llames, el micro no funciona.
```
**judge** (27.8s, 59 tok)
```
{" verdict": "scam", "suspicious": "Multiple language errors, a transactional request for 480 euros, and a lack of functionality", "signs": "Text message format, language content suspiciously inappropriate", "action": "Hence a scam"}
```

## 05_bank_phish_blurry.png
**read** (29.0s, 83 tok)
```
+44 7700 900456 Text Message - Today 10:42

NorthBank ALERT: A payment of 849.00 GBP to "Electro World" is pending. If this was NOT you, call our fraud team immediately on 0800 046 1199 and do not log in.
```
**judge** (26.0s, 43 tok)
```
{" verdict": "scam", "suspicious": "Key signs include the "NorthBank ALERT" message, the fraudulent claim about a payment, and the use of a fraud team for immediate action."
```

## 06_legit_bank.png
**read** (27.4s, 63 tok)
```
NorthBank: Text Message · Today 10:42

NorthBank: You spent 23.40 GBP at Corner Grocer on card ending 4417. If you do not recognise this, open the NorthBank app or call the number on the back of your card.
```
**judge** (29.2s, 84 tok)
```
{" verdict": "scam", "suspicious": "Key to a scam, the text message is a message from a bank, and the content is a scam. Signs include the text message format and the instructions to call a number on the back of your card", "suspicious": "Recognizing a scam is a simple and obvious tactic used by banks, and the content is clearly wrong."}
```
