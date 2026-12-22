import os
import time
import subprocess
import requests
from dotenv import load_dotenv
from google import genai

# Muat variabel rahasia dari file .env
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

if not all([GEMINI_API_KEY, TELEGRAM_TOKEN, CHAT_ID]):
    raise ValueError("❌ Pastikan GEMINI_API_KEY, TELEGRAM_TOKEN, dan CHAT_ID sudah diisi di file .env!")

client = genai.Client(api_key=GEMINI_API_KEY)
BASE_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"
LOG_FILE = "server.log"
TARGET_SERVICE = "mock_service.py"

def tanya_otak_ai(pesan_error):
    print("🧠 Otak AI sedang menganalisis akar masalah...")
    prompt = f"""
    Kamu adalah Autonomous DevOps Agent. Log server mendeteksi error berikut:
    "{pesan_error}"
    
    Berikan ringkasan super singkat (maksimal 100 kata) untuk notifikasi HP:
    1. Diagnosa singkat
    2. Rekomendasi tindakan (misal: Restart layanan)
    """
    daftar_model = ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite"]
    
    for nama_model in daftar_model:
        try:
            response = client.models.generate_content(
                model=nama_model,
                contents=prompt,
            )
            return response.text
        except Exception as e:
            print(f"⚠️ Model {nama_model} sedang sibuk ({e}), mencoba cadangan...")
            time.sleep(2)
            
    return (
        "⚠️ Server AI sedang mengalami antrean tinggi (503).\n"
        "1. Diagnosa Awal: Terdeteksi error kritis pada log layanan.\n"
        "2. Rekomendasi: Segera lakukan restart layanan untuk memulihkan sistem."
    )

def kirim_laporan_dengan_tombol(pesan):
    print("📱 Mengirim laporan + tombol izin aksi ke Telegram...")
    url = f"{BASE_URL}/sendMessage"
    tombol = {
        "inline_keyboard": [
            [
                {"text": "🔧 Restart Server Sekarang", "callback_data": "aksi_restart"},
                {"text": "❌ Abaikan", "callback_data": "aksi_abaikan"}
            ]
        ]
    }
    requests.post(url, json={"chat_id": CHAT_ID, "text": pesan, "reply_markup": tombol})

def kirim_pesan_biasa(pesan):
    requests.post(f"{BASE_URL}/sendMessage", json={"chat_id": CHAT_ID, "text": pesan})

def tunggu_keputusan_bos():
    print("⏳ Menunggu konfirmasi tombol dari Telegram...")
    resp = requests.get(f"{BASE_URL}/getUpdates").json()
    offset = resp["result"][-1]["update_id"] + 1 if resp.get("result") else 0

    while True:
        updates = requests.get(f"{BASE_URL}/getUpdates", params={"offset": offset, "timeout": 10}).json()
        for item in updates.get("result", []):
            offset = item["update_id"] + 1
            if "callback_query" in item:
                pilihan = item["callback_query"]["data"]
                callback_id = item["callback_query"]["id"]
                requests.post(f"{BASE_URL}/answerCallbackQuery", json={"callback_query_id": callback_id})
                return pilihan
        time.sleep(1)

def eksekusi_restart_server():
    print(f"🦾 TANGAN AI BERGERAK: Menyalakan ulang {TARGET_SERVICE}...")
    subprocess.Popen(["python", TARGET_SERVICE])
    kirim_pesan_biasa(f"✅ EKSEKUSI BERHASIL: {TARGET_SERVICE} sudah dinyalakan ulang dan kembali beroperasi normal!")

# ==========================================
# PROGRAM UTAMA AGENT
# ==========================================
print("=== AUTONOMOUS DEVOPS AGENT AKTIF ===")

# Pastikan file server.log ada sebelum dibaca
open(LOG_FILE, "a").close()

with open(LOG_FILE, "r") as file:
    file.seek(0, 2)

    while True:
        baris_baru = file.readline()

        if not baris_baru:
            time.sleep(1)
            continue

        if "ERROR" in baris_baru or "CRITICAL" in baris_baru:
            log_bersih = baris_baru.strip()
            print(f"\n🚨 INSIDEN TERDETEKSI: {log_bersih}")
            
            analisa = tanya_otak_ai(log_bersih)
            laporan = (
                f"🚨 INSIDEN SERVER TERDETEKSI!\n\n"
                f"Log:\n{log_bersih}\n\n"
                f"📋 ANALISA AI:\n{analisa}\n\n"
                f"Apakah saya harus mengeksekusi perbaikan sekarang?"
            )
            
            kirim_laporan_dengan_tombol(laporan)
            keputusan = tunggu_keputusan_bos()
            
            if keputusan == "aksi_restart":
                print("👍 Tindakan disetujui!")
                eksekusi_restart_server()
                file.seek(0, 2)
            else:
                print("🛑 Tindakan diabaikan.")
                kirim_pesan_biasa("👌 Baik, tindakan dibatalkan. Agent kembali memantau.")
        else:
            print(f"👀 Aman: {baris_baru.strip()}")