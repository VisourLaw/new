from time import sleep
from datetime import datetime
from uuid import uuid4
from curl_cffi import requests
import json

# 🔑 ใส่คีย์ของคุณตรงนี้
CDS_KEY = "35259e31-80cb-4af0-a52f-5de8492e38c4"

# Public Key ของ Roblox (Arkose)
PUBLIC_KEY = "476068BF-9607-4799-B53D-966BE98E2B81"


def generate_realtime_cookies():
    """สร้างคุกกี้ Roblox แบบ realistic ตามเวลาปัจจุบัน"""
    now = datetime.now()
    current_date = now.strftime("%m/%d/%Y %H:%M:%S")

    cookies = {
        "rbx-ip2": "1",
        "RBXEventTrackerV2": f"CreateDate={current_date}&rbxid=&browserid={int(now.timestamp() * 1000)}",
        "GuestData": "UserID=-" + str(int(now.timestamp() * 1000) % 1000000000),
        "RBXPaymentsFlowContext": f"{uuid4()},",
        "RBXcb": "RBXViralAcquisition%3Dfalse%26RBXSource%3Dfalse%26GoogleAnalytics%3Dfalse"
    }
    return cookies


def solve_with_cds(roblox_session, blob, proxy, cookies=None):
    """Solve FunCaptcha using CDS Solver"""
    try:
        session = requests.Session()

        # ✅ สร้างคุกกี้อัตโนมัติแบบ realtime ถ้าไม่ได้ส่งเข้ามาเอง
        if cookies is None:
            cookies = generate_realtime_cookies()

        # ✅ สร้าง task เพื่อเริ่มแก้ captcha
        task = session.post("https://cds-solver.com/createTask", json={
            "api_key": CDS_KEY,
            "site_key": PUBLIC_KEY,
            "browser_version": 141,
            "locale": "en-US",
            "proxy": proxy,
            "blob": blob,
            "cookies": cookies
        }, timeout=120).json()

        task_id = task.get("task_id") or task.get("taskId")
        if not task_id:
            print("❌ ไม่พบ task_id จาก CDS response:", task)
            return None

        # ⏳ รอผลลัพธ์ (poll ทุก 0.3 วินาที)
        count = 0
        while count <= 120:
            payload = {
                "api_key": CDS_KEY,
                "task_id": task_id
            }
            token_resp = session.post("https://cds-solver.com/getTask", json=payload, timeout=30).json()
            status = token_resp.get("status")

            if status == "processing":
                count += 1
                sleep(0.3)
                continue

            if status == "success":
                token = token_resp.get("token")
                print("✅ ได้ token แล้ว!")
                return token

            print("❌ solve ล้มเหลว:", token_resp)
            return None

    except Exception as e:
        print(f"⚠️ Error: {e}")
        return None


def get_token(roblox_session: requests.Session, blob, proxy, cookies=None):
    """Main solver (CDS only)"""
    return solve_with_cds(roblox_session, blob, proxy, cookies)