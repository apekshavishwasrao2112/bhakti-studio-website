import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST


@csrf_exempt
@require_POST
def chat(request):
    try:
        data = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"reply": "Invalid request"})
    message = str(data.get("message", "")).strip()
    if not message:
        return JsonResponse({"reply": "Invalid request"})
    lowered = message.lower()
    if any(word in lowered for word in ("price", "charges", "cost", "किंमत", "पैसे", "rate")):
        reply = """💰 प्रचार गीत बनवण्याचे चार्जेस 🎵<br><br>🎧 मोठी निवडणूक प्रचारगीतं 👇<br>1 गाणं — ₹3,500<br>2 गाणी — ₹6000<br>3 गाणी — ₹9000<br><br>🎬 नाव & चिन्हासह रील प्रचारगीतं 👇<br>₹2000 प्रति रील<br><br>🔥 स्मार्ट सॉंग <br>₹1500 प्रति गाणे"""
    elif any(word in lowered for word in ("rickshaw", "announcement", "रिक्शा", "रिक्षा", "speaker", "प्रचार", "demo", "playlist", "songs", "गाणी", "डेमो", "music")):
        reply = """🚕 रिक्षा अनाउन्समेंट चार्जेस 👇<br><br>🔶 ५ मिनिटांचा प्रीमियम प्रचार पॅकेज <br>💰 ₹6000<br><br>🟧 2 - 2.30 मिनिटांचा प्रचार <br>💰 ₹3500<br><br>🟨 1.30 मिनिटांचा शॉर्ट प्रचार <br>💰 ₹2500<br><br>📞 बुकिंगसाठी कॉल करा<br>👉 9146940518"""
    elif any(word in lowered for word in ("location", "address", "map", "कुठे", "लोकेशन", "पत्ता")):
        reply = """📍 आमचे स्टुडिओ लोकेशन 👇<br><br>🎙 Bhakti Recording Studio<br>Junnar, Pune<br><br><a href="https://www.google.com/maps?q=19.1138352,74.1761465" target="_blank" rel="noopener noreferrer" class="location-btn">📍 View Location</a>"""
    elif any(word in lowered for word in ("booking", "book", "बुकिंग", "बुक", "slot", "appointment")):
        reply = """📅 बुकिंगसाठी खालील बटनावर क्लिक करा 👇<br><br>🎙️ Bhakti Studio मध्ये तुमचा स्लॉट बुक करा.<br><br>📞 थेट बुकिंगसाठी कॉल करा:<br>👉 9146940518<br><br><a href="/booking" class="location-btn">📅 Book Your Slot</a>"""
    else:
        reply = """कृपया प्रश्न स्पष्ट लिहा 🙏<br><br>Example:<br>• price<br>• location<br>• demo<br>• रिक्षा"""
    return JsonResponse({"reply": reply})


@require_POST
def admin_ai_chat(request):
    from demos.models import Demo
    from bookings.models import Booking

    if (
        not request.user.is_authenticated
        or not request.user.is_active
        or not request.user.is_staff
    ):
        return JsonResponse({"reply": "Admin authentication required."}, status=401)
    try:
        data = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"reply": "Invalid request"}, status=400)
    if data.get("action") == "confirm-delete":
        if not request.user.has_perm("demos.delete_demo"):
            return JsonResponse({"reply": "Demo delete permission required."}, status=403)
        demo = Demo.objects.filter(id=data.get("id")).first()
        if demo:
            demo.delete()
            return JsonResponse({"reply": "Demo deleted successfully."})
        return JsonResponse({"reply": "No matching demo was found."})
    if data.get("action") == "cancel-delete":
        return JsonResponse({"reply": "Delete cancelled."})
    language = data.get("language")
    category = data.get("category")
    video_url = data.get("video_url")
    if language and category and video_url:
        existing_demo = Demo.objects.filter(
            video_url=video_url,
            language=language,
            category=category,
        ).exists()
        required_permissions = {
            "demos.change_demo" if existing_demo else "demos.add_demo"
        }
        if Demo.objects.filter(language=language, category=category).exists():
            required_permissions.add("demos.change_demo")
        if not request.user.has_perms(required_permissions):
            return JsonResponse({"reply": "Demo management permission required."}, status=403)
        Demo.objects.filter(language=language, category=category).update(is_new=False)
        Demo.objects.update_or_create(
            video_url=video_url,
            language=language,
            category=category,
            defaults={"title": "New Marathi Demo" if language == "marathi" else "New Hindi Demo", "is_new": True},
        )
        return JsonResponse({"reply": "Video added successfully!"})

    message = str(data.get("message", "")).strip()
    lowered = message.lower()
    if "booking" in lowered or "बुकिंग" in message:
        if not request.user.has_perm("bookings.view_booking"):
            return JsonResponse({"reply": "Booking view permission required."}, status=403)
        status = None
        for value in ("Pending", "Confirmed", "Rejected", "Completed"):
            if value.lower() in lowered or value in message:
                status = value
        qs = Booking.objects.all()
        if status:
            qs = qs.filter(status=status)
        if "how many" in lowered or "count" in lowered or "किती" in message:
            return JsonResponse({"reply": f"Total matching bookings: {qs.count()}"})
        lines = [f"{b.id}. {b.name} - {b.status}" for b in qs[:50]]
        return JsonResponse({"reply": "<br>".join(lines) or "No bookings found."})
    return JsonResponse({"reply": "Please use a demo add command or booking query."})
