import speech_recognition as sr
import pyttsx3
import requests

API_URL = "http://127.0.0.1:5000/check_upi"  # Your Flask API

# 🎙 Speech to Text
def listen_hindi():
    recognizer = sr.Recognizer()
    mic = sr.Microphone()

    with mic as source:
        print("🎤 कहिए... (Speak now)")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)

    try:
        text = recognizer.recognize_google(audio, language="hi-IN")
        print("📝 आपने कहा:", text)
        return text
    except Exception as e:
        print(f"⚠ वॉइस रिकग्निशन असफल: {e}")
        return None

# 🔊 Text to Speech
def speak_hindi(text):
    engine = pyttsx3.init()
    engine.setProperty("rate", 150)  # बोलने की गति
    engine.say(text)
    engine.runAndWait()

# 🌐 Send UPI to API
def check_upi_with_api(upi_id):
    response = requests.post(API_URL, json={"upi_id": upi_id})
    if response.status_code == 200:
        return response.json()
    else:
        return {"error": "API से कनेक्शन विफल"}

if __name__ == "__main__":
    speak_hindi("कृपया UPI आईडी बोलें या टाइप करें।")

    # Try speech first
    spoken_text = listen_hindi()

    # If speech fails → fallback to keyboard
    if not spoken_text:
        spoken_text = input("⌨ कृपया UPI ID टाइप करें: ")

    if spoken_text:
        # Replace Hindi "एट द रेट" etc. with "@"
        upi_id = (
            spoken_text.replace(" ", "")
            .replace("एटदरेट", "@")
            .replace("atthe rate", "@")
            .replace("attherate", "@")
        )

        result = check_upi_with_api(upi_id)

        if "fraudulent" in result:
            if result["fraudulent"]:
                msg = f"⚠ सावधान! यह UPI आईडी संदिग्ध है। धोखाधड़ी की संभावना {result['fraud_probability']*100:.0f} प्रतिशत है।"
            else:
                msg = f"✅ यह UPI आईडी सुरक्षित लग रही है। धोखाधड़ी की संभावना {result['fraud_probability']*100:.0f} प्रतिशत है।"

            print(msg)
            speak_hindi(msg)
        else:
            print(result["error"])
            speak_hindi("एपीआई से कनेक्शन विफल।")