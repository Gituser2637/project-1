import re
import requests
import webbrowser
import pyperclip
import sys
import os
import csv
import tempfile
from gtts import gTTS
import playsound

API_URL = "http://127.0.0.1:5000/check_upi"  # Flask API endpoint
GOVT_PORTAL_URL = "https://cybercrime.gov.in/Webform/suspect_search_repository.aspx"
FEEDBACK_FILE = "upi_feedback.csv"

# ---------- TTS Helper ----------
def speak_hi(text: str, speak: bool = True):
    """Print full text (with emojis), but speak only clean Hindi text."""
    print(text)
    if not speak:
        return
    try:
        # keep Hindi (U+0900–U+097F), digits, basic punctuation, ASCII words; drop emojis/symbols
        clean_text = re.sub(r'[^\w\s\u0900-\u097F.,!?:/-]', '', text)
        clean_text = clean_text.strip()
        if not clean_text:
            return
        tmpfile = os.path.join(tempfile.gettempdir(), "tts_hi.mp3")
        tts = gTTS(text=clean_text, lang="hi")
        tts.save(tmpfile)
        playsound.playsound(tmpfile)
        os.remove(tmpfile)
    except Exception as e:
        print("TTS error:", e)

# ---------- Small helpers ----------
DIV = "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

def print_menu_header():
    print("\n" + DIV)
    print("🤖  हिन्दी एआई सहायक प्रारम्भ हुआ")
    print(DIV + "\n")
    print("🟢 विकल्प 1 →  U P I आईडी की जाँच करें")
    print("🟡 विकल्प 2 →  भुगतान से पहले धोखाधड़ी की सामान्य चालें जानें")
    print("🔵 विकल्प 3 →  यदि धोखाधड़ी हो चुकी है तो सरकार से जुड़ें")
    print("🔴 exit →  कार्यक्रम बंद करें\n")
    print(DIV)

def ensure_feedback_file():
    if not os.path.exists(FEEDBACK_FILE):
        with open(FEEDBACK_FILE, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["upi_id", "portal_suspicious"])  # header

def save_feedback(upi_id: str, suspicious_answer: str):
    ensure_feedback_file()
    with open(FEEDBACK_FILE, "a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([upi_id, suspicious_answer.strip()])

# ---------- UPI Extractor ----------
UPI_REGEX = r'([a-zA-Z0-9.\-]{2,}@[a-zA-Z0-9.\-]{2,})'

def extract_upi(text: str) -> str:
    if not text:
        return ""
    m = re.search(UPI_REGEX, text)
    return m.group(1) if m else ""

# ---------- API Call ----------
def check_upi_with_api(upi_id: str):
    try:
        r = requests.post(API_URL, json={"upi_id": upi_id}, timeout=10)
        if r.status_code == 200:
            return r.json()
        return {"error": f"API error: {r.status_code}"}
    except Exception as e:
        return {"error": f"API connection failed: {e}"}

# ---------- Govt Portal ----------
def open_portal_simple(upi_id: str):
    """Open govt portal and copy UPI to clipboard."""
    pyperclip.copy(upi_id)
    speak_hi("U P I आईडी क्लिपबोर्ड में कॉपी कर दी गई है। सरकारी पोर्टल खुल रहा है।")
    webbrowser.open(GOVT_PORTAL_URL)

# ---------- Verify Flow (Option 1) ----------
def action_verify_flow(upi_id: str):
    # Note: no duplicate prompt here; main already asked for UPI ID.
    print("\n" + DIV)
    speak_hi(f"U P I आईडी प्राप्त: {upi_id}")

    result = check_upi_with_api(upi_id)
    if "error" in result:
        speak_hi("ए पी आई से कनेक्शन विफल। कृपया बाद में प्रयास करें।")
        print(DIV + "\n")
        return

    prob = float(result.get("fraud_probability", 0.0))
    is_fraud = bool(result.get("fraudulent", False))

    if is_fraud:
        msg = f"⚠ सावधान! इस U P I आईडी में धोखाधड़ी की संभावना {int(prob*100)} प्रतिशत है।"
    else:
        msg = f"यह U P I आईडी सुरक्षित प्रतीत होती है। धोखाधड़ी की संभावना {int(prob*100)} प्रतिशत है।"
    speak_hi(msg)

    # Offer opening portal, but WAIT for user to come back before asking feedback.
    speak_hi("क्या आप सरकारी साइबर पोर्टल पर इसे जाँचना चाहेंगे? (हाँ/नहीं)")
    ans = input("👉 जवाब दें (हाँ/नहीं): ").strip().lower()
    if any(x in ans for x in ["haan", "हाँ", "ha", "han", "yes", "ji"]):
        open_portal_simple(upi_id)
        speak_hi("जब आप पोर्टल से लौट आएँ, यहाँ 'वापस' लिखकर Enter दबाएँ।")
        _ = input("👉 'वापस' टाइप करें जब आप लौट आएँ: ")

        # Ask portal feedback ONCE after user returns
        speak_hi("क्या पोर्टल पर यह U P I आईडी संदिग्ध दिखी? (हाँ/नहीं)")
        feedback = input("👉 जवाब दें (हाँ/नहीं): ").strip()
        save_feedback(upi_id, feedback)

        if any(x in feedback.lower() for x in ["haan", "हाँ", "ha", "han", "yes", "ji"]):
            speak_hi("सलाह: इस U P I आईडी पर भुगतान न करें।")
        else:
            speak_hi("धन्यवाद, आपकी प्रतिक्रिया सुरक्षित कर ली गई है।")

    # Advisory (no yes/no here)
    print("\n" + DIV)
    speak_hi("यदि धोखाधड़ी का संदेह हो, तो आप 1930 सरकारी हेल्पलाइन पर कॉल कर सकते हैं या विकल्प 3 चुनकर सरकार से जुड़ने की जानकारी लें।")
    print(DIV + "\n")

# ---------- Trap Guidelines (Option 2) ----------
def show_scam_traps():
    print("\n" + DIV)
    speak_hi("यहाँ कुछ सामान्य धोखाधड़ी की चालें बताई जा रही हैं:")
    lines = [
        "1. भुगतान प्राप्त करते समय U P I PIN माँगना।",
        "2. नकली ग्राहक सेवा बनकर OTP माँगना।",
        "3. लॉटरी/इनाम का लालच देना।",
        "4. लिंक भेजकर नकली ऐप डाउनलोड करवाना।",
        "5. बैंक अधिकारी बनकर कॉल करना।",
        "6. तात्कालिक दबाव डालना (अभी तुरंत भुगतान करें)।",
    ]
    for ln in lines:
        speak_hi(ln)
    print(DIV + "\n")
    speak_hi("सतर्क रहें और कभी भी U P I PIN साझा न करें।")
    print(DIV + "\n")

# ---------- Govt Contact Info (Option 3) ----------
def govt_contact_info():
    print("\n" + DIV)
    speak_hi("यदि आपके साथ धोखाधड़ी हो चुकी है, तो तुरंत ये कदम उठाएँ:")
    contacts = [
        "1. साइबर क्राइम हेल्पलाइन 1930 पर तुरंत कॉल करें।",
        "2. राष्ट्रीय साइबर अपराध रिपोर्टिंग पोर्टल cybercrime.gov.in पर शिकायत दर्ज करें।",
        "3. निकटतम पुलिस थाना में FIR दर्ज कराएँ।",
        "4. अपने बैंक के ग्राहक सेवा केंद्र से तुरंत संपर्क करें।",
        "5. ईमेल: helpdesk@cybercrime.gov.in पर विस्तृत शिकायत भेजें।",
    ]
    for c in contacts:
        speak_hi(c)
    print(DIV + "\n")
    speak_hi("आपकी त्वरित कार्रवाई से नुकसान कम हो सकता है।")
    print(DIV + "\n")

# ---------- Main Loop ----------
def main():
    print_menu_header()
    # Also speak concise intro so voice users hear it up-front
    speak_hi("हिन्दी एआई सहायक तैयार है। उपलब्ध विकल्प: 1, 2, 3 या exit.", speak=True)

    while True:
        choice = input("👉 कृपया अपना विकल्प दर्ज करें (1 / 2 / 3 / exit): ").strip()

        if choice.lower() in ["exit", "quit", "बंद", "खत्म"]:
            print("\n" + DIV)
            speak_hi("धन्यवाद")
            speak_hi("सुरक्षित रहें और साइबर धोखाधड़ी से बचाव हेतु 1930 हेल्पलाइन नंबर याद रखें।")
            print(DIV + "\n")
            break

        if choice == "1":
            print("\n" + DIV)
            upi_id = input("⌨ कृपया UPI ID दर्ज करें: ").strip()
            if upi_id:
                action_verify_flow(upi_id)
            else:
                speak_hi("मान्य UPI आईडी दर्ज करें।")
            print_menu_header()

        elif choice == "2":
            show_scam_traps()
            print_menu_header()

        elif choice == "3":
            govt_contact_info()
            print_menu_header()

        else:
            speak_hi("अमान्य विकल्प। कृपया 1, 2 या 3 चुनें।")
            # keep menu visible for clarity
            print_menu_header()

if __name__ == "__main__":
    try:
        requests.get("http://127.0.0.1:5000/", timeout=3)
    except Exception:
        print("⚠ ए पी आई चालू नहीं है। कृपया पहले ए पी आई शुरू करें।")
        sys.exit(1)

    main()