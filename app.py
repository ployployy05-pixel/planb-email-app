import json
import os
import re
import smtplib
import urllib.request
from datetime import datetime
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr

import pandas as pd
import requests
import streamlit as st

# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="Plan B Media - Automation System Email",
    page_icon="📢",
    layout="wide",
)

DEFAULT_SHEET_URL = "https://docs.google.com/spreadsheets/d/1PIMnucnqJmpCdnMLa13_7nuP9lOiEoXuFgVGlW5AGuw/edit?gid=1224436480#gid=1224436480"
GITHUB_RAW_BASE = (
    "https://raw.githubusercontent.com/ployployy05-pixel/planb-email-app/main/"
)
CREDENTIAL_DRIVE_URL_DEFAULT = "https://drive.google.com/drive/folders/1BXs65eLHSH0RSmyC7JF0LneUlr7kaMrC"
EXCLUSIVE_CAMPAIGN_DRIVE_URL = "https://drive.google.com/drive/u/0/folders/1UVjdcX7iqZQzsMvf2frsBkLnH1foX9ZV"


def _get_secret_or_env(key, default=""):
  try:
    if key in st.secrets:
      return str(st.secrets[key])
  except Exception:
    pass
  return str(os.getenv(key, default))


# ==========================================
# CREDENTIALS & SECRETS (กำหนดค่าเป็น Plan B Media เป็นหลัก)
# ==========================================
PLANB_EMAIL = "wichayada.ph@planbmedia.co.th"
GMAIL_USER = _get_secret_or_env("GMAIL_USER", "ployployy05@gmail.com").strip()
GMAIL_APP_PASS = (
    _get_secret_or_env("EMAIL_PASSWORD", "rdscfamzjpofgscg")
    .replace(" ", "")
    .strip()
)
GEMINI_API_KEY = _get_secret_or_env("GEMINI_API_KEY", "").strip()


def get_csv_url(sheet_url):
  try:
    sheet_id_match = re.search(r"/d/([a-zA-Z0-9-_]+)", sheet_url)
    sheet_id = sheet_id_match.group(1) if sheet_id_match else sheet_url
    gid_match = re.search(r"gid=([0-9]+)", sheet_url)
    gid = gid_match.group(1) if gid_match else "0"
    return f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}"
  except Exception:
    return None


@st.cache_data(ttl=300)
def load_sheet_dataframe(sheet_url):
  csv_url = get_csv_url(sheet_url)
  if not csv_url:
    return pd.DataFrame()
  return pd.read_csv(csv_url)


# ==========================================
# MEDIA TEMPLATES DATA (NEW MEDIA MODE)
# ==========================================
MEDIA_FOLDERS = {
    "The 20": {
        "title": "The 20",
        "description": (
            "สื่อดิจิทัล DOOH ยาวที่สุดในโลก 2.5 กม. บนทางด่วน CBD เหมาะกับ"
            " Tech, ยานยนต์, แบรนด์ใหญ่ระดับองค์กร, สถาบันการเงิน, พลังงาน"
            " ที่ต้องการ Impact สูง"
        ),
        "subject": (
            '[Plan B Media] OUTDOOR TRENDS: สื่อใหม่ล่าสุด "The 20"'
            " สัมผัสประสบการณ์ใหม่กับ DOOH ที่ยาวที่สุดในโลก"
        ),
        "drive_link": (
            "https://drive.google.com/drive/folders/1BXs65eLHSH0RSmyC7JF0LneUlr7kaMrC"
        ),
        "body_intro": """สวัสดีค่ะ {{Sale name}} ขอแนะนำสื่อ <b>The 20</b> สื่อดิจิทัลใหม่ล่าสุด จาก Plan B เพื่อเฉลิมฉลองครบรอบ 20 ปีของเรา โดยสื่อนี้ได้พลิกโฉม ป้ายโฆษณา Serie Poles เดิม ให้กลายเป็น จอ LED กว่า 74 จอ ที่เรียงรายตลอดเส้นทางยาวกว่า 2.5 กม. บนทางด่วนพิเศษเฉลิมมหานคร ใจกลาง Prime CBD""",
        "images": ["the20_1.jpg", "the20_2.jpg", "the20_3.jpg"],
    },
    "Central Network [New Package]": {
        "title": "Central Network [New Package]",
        "description": (
            "สื่อในห้างสรรพสินค้า CentralWorld ทั่วประเทศ เหมาะกับ แฟชั่น,"
            " เครื่องสำอาง, รองเท้า, ร้านค้า Retail, FMCG, สกินแคร์, ความงาม"
        ),
        "subject": (
            "[Plan B Media] อัปเกรด Central Network ใหม่ –"
            " สื่อในห้างครอบคลุมทั่วประเทศ พร้อมสื่อใหม่ใจกลาง CentralWorld"
        ),
        "drive_link": (
            "https://drive.google.com/drive/folders/1jKRJBAlKcpauiUaNxTC0CuzK67_D6uOU"
        ),
        "body_intro": """สวัสดีค่ะ ทางเราขอแนะนำแพ็กเกจ <b>Central Network</b> ที่อัปเกรดครั้งใหญ่ โดยเปิดตัว CentralWorld 360 – สื่อดิจิทัลใหม่ล่าสุดในรูปแบบ จอ LED ทรงโค้งแบบ Tower Wraparound บริเวณลิฟต์แก้ว CentralWorld""",
        "images": [
            "central_w360_1.jpg",
            "central_w360_2.jpg",
            "central_w360_3.jpg",
        ],
    },
    "The Skyline": {
        "title": "The Skyline",
        "description": (
            "ป้ายภาพนิ่งขนาดใหญ่ทางเข้าสนามบินสุวรรณภูมิ เหมาะกับ"
            " สินค้าพรีเมียม, ท่องเที่ยว, โรงแรม, สายการบิน, อสังหาริมทรัพย์,"
            " ลักชัวรี"
        ),
        "subject": (
            "[Plan B Media] OUTDOOR TRENDS: โอกาสเข้าถึงกลุ่มผู้บริโภคระดับพรีเมียม"
            " ด้วยสื่อใหม่ ‘THE SKYLINE’"
        ),
        "drive_link": (
            "https://drive.google.com/drive/folders/1BXs65eLHSH0RSmyC7JF0LneUlr7kaMrC"
        ),
        "body_intro": """สวัสดีค่ะ หากคุณต้องการสร้างแบรนด์ให้โดดเด่น และเข้าถึงกลุ่มลูกค้าระดับพรีเมียม {{Sale name}} ขอแนะนำสื่อใหม่ <b>The Skyline</b> สื่อโฆษณาป้ายภาพนิ่งขนาดใหญ่ บนถนนทางเข้าสนามบินสุวรรณภูมิ""",
        "images": ["skyline_1.jpg", "skyline_2.jpg", "skyline_1.jpg"],
    },
    "rama 9 connected": {
        "title": "rama 9 connected",
        "description": (
            "สื่อดิจิทัลใจกลาง CBD พระราม 9 ย่านธุรกิจ RCA เหมาะกับ ออฟฟิศ"
            " B2B, คลินิก, โรงพยาบาล, สถาบันการศึกษา"
        ),
        "subject": (
            '[Plan B Media] OUTDOOR TRENDS: สื่อใหม่ล่าสุด "Rama 9 Connected"'
            " สื่อโฆษณาใจกลาง CBD พระราม 9"
        ),
        "drive_link": (
            "https://drive.google.com/drive/folders/1E8SfEFV2k7kmFBbiaj0atsQJrgwIB7Ij"
        ),
        "body_intro": """ขอแนะนำ <b>“RAMA 9 Connected”</b> สื่อโฆษณาดิจิทัลใหม่ล่าสุดใจกลาง CBD พระราม 9 ที่พร้อมให้บริการตั้งแต่วันที่ 1 มีนาคม 2025""",
        "images": ["rama9_1.jpg", "rama9_2.jpg", "rama9_1.jpg"],
    },
}


# 🧼 HELPER FUNCTION: สกัดข้อมูลรายชื่อ (ยึดชื่อบริษัทเป็นหลักเมื่อไม่มีชื่อผู้ติดต่อ)
def extract_sheet_data(record):
  c_name, comp_name = "", ""
  for k, v in record.items():
    key_str = str(k).strip().lower()
    val_str = str(v).strip() if pd.notna(v) else ""
    if (
        key_str in ["name", "ชื่อผู้ติดต่อ", "contact name", "ชื่อ", "contact"]
        and val_str
    ):
      c_name = val_str
      break

  for k, v in record.items():
    key_str = str(k).strip().lower()
    val_str = str(v).strip() if pd.notna(v) else ""
    if (
        key_str
        in [
            "company name",
            "ชื่อบริษัท",
            "company",
            "แบรนด์",
            "brand",
            "บริษัท",
        ]
        and val_str
    ):
      comp_name = val_str
      break

  invalid_terms = ["-", "none", "nan", "null", ""]
  if c_name.lower() in invalid_terms:
    c_name = ""
  if comp_name.lower() in invalid_terms:
    comp_name = ""

  return c_name, comp_name


def resolve_greeting_and_company(record):
  """คืนค่า (greeting_name, closing_target, company_display, c_name, comp_name) โดยยึดชื่อบริษัทเป็นหลัก"""
  c_name, comp_name = extract_sheet_data(record)
  company_display = comp_name or c_name or "ลูกค้า"
  if c_name:
    greeting_name = c_name
    closing_target = f"คุณ{c_name}" if not c_name.startswith("คุณ") else c_name
  elif comp_name:
    greeting_name = f"ทีมงาน {comp_name}"
    closing_target = f"ทาง {comp_name}"
  else:
    greeting_name = "ลูกค้า"
    closing_target = "ทางลูกค้า"
  return greeting_name, closing_target, company_display, c_name, comp_name


# 🧹 HELPER FUNCTION: แทนที่ตัวแปรในข้อความ
def replace_placeholders(
    text,
    greeting_name,
    closing_target,
    sale_name,
    phone_num,
    pitch_text="",
    sale_email="",
):
  result = str(text)
  result = result.replace("{{Greeting Name}}", greeting_name).replace(
      "{Greeting Name}", greeting_name
  )
  result = result.replace("{{Closing Target}}", closing_target).replace(
      "{Closing Target}", closing_target
  )
  result = result.replace("{{Sale name}}", sale_name).replace(
      "{Sale name}", sale_name
  )
  result = result.replace("{{Tel}}", phone_num).replace("{Tel}", phone_num)
  if sale_email:
    result = result.replace("{{Sale Email}}", sale_email).replace(
        "{Sale Email}", sale_email
    )
  if pitch_text:
    result = result.replace("{{AI_PITCH}}", pitch_text).replace(
        "{AI_PITCH}", pitch_text
    )
  return result


# 🎨 1. HTML CARD - NEW MEDIA MODE
def build_new_media_card_html(
    media_key,
    greeting_name,
    closing_target,
    sale_name,
    phone_num,
    ai_pitch,
    sale_email,
    is_cid=False,
):
  info = MEDIA_FOLDERS.get(media_key, MEDIA_FOLDERS["The 20"])
  imgs = info.get("images", ["the20_1.jpg", "the20_2.jpg", "the20_3.jpg"])

  if is_cid:
    img_src1 = "cid:media_img_0"
    img_src2 = "cid:media_img_1" if len(imgs) > 1 else img_src1
    img_src3 = "cid:media_img_2" if len(imgs) > 2 else img_src1
  else:
    img_src1 = f"{GITHUB_RAW_BASE}{imgs[0]}"
    img_src2 = f"{GITHUB_RAW_BASE}{imgs[1]}" if len(imgs) > 1 else img_src1
    img_src3 = f"{GITHUB_RAW_BASE}{imgs[2]}" if len(imgs) > 2 else img_src1

  body_text = replace_placeholders(
      info["body_intro"], greeting_name, closing_target, sale_name, phone_num
  )

  return f"""
    <!DOCTYPE html>
    <html>
    <head><meta charset="UTF-8"></head>
    <body style="margin:0; padding:20px 0; background-color:#f1f5f9; font-family:'Sukhumvit Set', Arial, sans-serif;">
        <table align="center" border="0" cellpadding="0" cellspacing="0" width="100%" style="max-width: 600px; background-color: #ffffff; border-radius: 16px; overflow: hidden; border: 1px solid #e2e8f0; box-shadow: 0 4px 15px rgba(0,0,0,0.05);">
            <tr>
                <td style="padding: 22px 30px; background: #0f172a;">
                    <table border="0" cellpadding="0" cellspacing="0" width="100%">
                        <tr>
                            <td style="font-size: 22px; font-weight: 800; color: #ffffff;">Plan•B <span style="font-size: 11px; color: #38bdf8; font-weight: 700; letter-spacing: 1px;">MEDIA</span></td>
                            <td align="right" style="font-size: 11px; font-weight: 700; color: #94a3b8; text-transform: uppercase;">SPECIAL OOH RECOMMENDATION</td>
                        </tr>
                    </table>
                </td>
            </tr>
            <tr>
                <td style="padding: 26px 30px 16px 30px; font-size: 15px; line-height: 1.6; color: #334155;">
                    <p style="margin: 0 0 12px 0; font-size: 16px; font-weight: 700; color: #0f172a;">เรียน {greeting_name}</p>
                    <div style="background-color: #f0f9ff; border-left: 4px solid #0284c7; padding: 12px 16px; border-radius: 6px; margin-bottom: 16px; font-size: 14px; color: #0369a1; font-weight: 500;">
                        💡 {ai_pitch}
                    </div>
                    <p style="margin: 0 0 16px 0;">{body_text}</p>
                </td>
            </tr>
            <tr>
                <td style="padding: 0 30px 20px 30px;">
                    <div style="margin-bottom: 10px; border-radius: 10px; overflow: hidden; border: 1px solid #e2e8f0;">
                        <img src="{img_src1}" width="540" style="width:100%; max-width:540px; height:auto; display:block;" alt="Media Highlight 1">
                    </div>
                    <table border="0" cellpadding="0" cellspacing="0" width="100%">
                        <tr>
                            <td width="49%" style="padding-right: 1%;">
                                <div style="border-radius: 8px; overflow: hidden; border: 1px solid #e2e8f0;">
                                    <img src="{img_src2}" width="265" style="width:100%; max-width:265px; height:auto; display:block;" alt="Media Highlight 2">
                                </div>
                            </td>
                            <td width="49%" style="padding-left: 1%;">
                                <div style="border-radius: 8px; overflow: hidden; border: 1px solid #e2e8f0;">
                                    <img src="{img_src3}" width="265" style="width:100%; max-width:265px; height:auto; display:block;" alt="Media Highlight 3">
                                </div>
                            </td>
                        </tr>
                    </table>
                </td>
            </tr>
            <tr>
                <td style="padding: 10px 30px 24px 30px; text-align: center;">
                    <table border="0" cellpadding="0" cellspacing="0" align="center" style="margin: 0 auto;">
                        <tr>
                            <td align="center" style="background-color: #0056b3; border-radius: 30px;">
                                <a href="{info['drive_link']}" target="_blank" style="display: inline-block; padding: 13px 30px; font-size: 14px; font-weight: 700; color: #ffffff; text-decoration: none;">
                                    📂 คลิกเปิดดู Media Plan & Rate Card ฉบับเต็ม (Google Drive) ➔
                                </a>
                            </td>
                        </tr>
                    </table>
                </td>
            </tr>
            <tr>
                <td style="padding: 22px 30px; background-color: #f8fafc; border-top: 1px solid #f1f5f9; font-size: 13px; color: #475569; line-height: 1.5;">
                    <p style="margin: 0 0 8px 0;">หาก{closing_target} สนใจสื่อ {info['title']} หรือสอบถามข้อมูลแพ็กเกจเพิ่มเติม สามารถติดต่อได้ที่เบอร์ {phone_num} หรือตอบกลับอีเมลนี้ได้เลยค่ะ</p>
                    <p style="margin: 0; font-weight: 700; color: #0f172a;">{sale_name} | {phone_num}<br><a href="mailto:{sale_email}" style="color: #0056b3; text-decoration: none;">{sale_email}</a></p>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """


# 🎨 2. HTML CARD - CREDENTIAL MODE
def build_credential_card_html(
    greeting_name,
    closing_target,
    sale_name,
    phone_num,
    sale_email,
    drive_url=CREDENTIAL_DRIVE_URL_DEFAULT,
    is_cid=False,
):
  mailto_reply = f"mailto:{sale_email}?subject=[นัดหมาย] สนใจสอบถามข้อมูลสื่อโฆษณา Plan B Media"

  if is_cid:
    img_classic = "cid:ooh_classic"
    img_digital = "cid:ooh_digital"
    img_retail = "cid:ooh_retail"
    img_transit = "cid:ooh_transit"
    img_airport = "cid:ooh_airport"
    img_international = "cid:ooh_international"
    img_footer_banner = "cid:ooh_footer_banner"
  else:
    img_classic = f"{GITHUB_RAW_BASE}Classic.png"
    img_digital = f"{GITHUB_RAW_BASE}Digital.jpg"
    img_retail = f"{GITHUB_RAW_BASE}Retail.jpg"
    img_transit = f"{GITHUB_RAW_BASE}Transit.jpg"
    img_airport = f"{GITHUB_RAW_BASE}Airport.jpg"
    img_international = f"{GITHUB_RAW_BASE}International.png"
    img_footer_banner = f"{GITHUB_RAW_BASE}footer_banner.jpg"

  return f"""
    <!DOCTYPE html>
    <html lang="th">
    <head>
        <meta charset="UTF-8">
    </head>
    <body style="margin: 0; padding: 20px 0; background-color: #f1f5f9; font-family: 'Sukhumvit Set', Arial, sans-serif;">
        <table align="center" border="0" cellpadding="0" cellspacing="0" width="580" style="width: 580px; max-width: 580px; margin: 0 auto; background-color: #ffffff; border-radius: 12px; overflow: hidden; border: 1px solid #cbd5e1; box-shadow: 0 8px 24px rgba(15,23,42,0.08);">
            <tr>
                <td style="background-color: #0b1a3a; padding: 20px 28px; color: #ffffff;">
                    <table width="100%" cellpadding="0" cellspacing="0" border="0">
                        <tr>
                            <td align="left" style="font-size: 22px; font-weight: 800; color: #ffffff; font-family: Arial, sans-serif;">Plan•B MEDIA</td>
                            <td align="right" style="font-size: 11px; color: #38bdf8; text-transform: uppercase; font-weight: 700; letter-spacing: 1px; font-family: Arial, sans-serif;">COMPANY CREDENTIAL 2026</td>
                        </tr>
                    </table>
                </td>
            </tr>
            <tr>
                <td style="padding: 26px 28px; color: #1e293b; font-size: 15px; line-height: 1.65; font-family: 'Sukhumvit Set', Arial, sans-serif;">
                    <div style="margin-bottom: 20px;">
                        เรียน {greeting_name},<br><br>
                        สวัสดีค่ะ ขออนุญาตแนะนำตัว พลอย Account Executive I, Sales จาก บริษัท แพลนบี มีเดีย นะคะ<br><br>
                        ขออนุญาตติดต่อเพื่อเสนอสื่อโฆษณานอกบ้าน (Out-of-Home Media) เพื่อช่วยยกระดับการรับรู้ของแบรนด์ให้เข้าถึงกลุ่มเป้าหมายได้อย่างแม่นยำและสร้าง Impact สูงสุดค่ะ
                    </div>
                    <table width="524" border="0" cellpadding="0" cellspacing="0" align="center" style="width: 524px; margin: 20px auto;">
                        <tr>
                            <td width="168" align="center" style="padding: 0 4px 12px 4px; vertical-align: top;">
                                <div style="width: 168px; height: 280px; overflow: hidden; border-radius: 8px; background-color: #ffffff;">
                                    <img src="{img_classic}" width="168" height="280" style="width: 168px; height: 280px; object-fit: cover; object-position: top; display: block; border-radius: 8px; border: 0;" alt="Classic Billboard">
                                </div>
                            </td>
                            <td width="168" align="center" style="padding: 0 4px 12px 4px; vertical-align: top;">
                                <div style="width: 168px; height: 280px; overflow: hidden; border-radius: 8px; background-color: #ffffff;">
                                    <img src="{img_digital}" width="168" height="280" style="width: 168px; height: 280px; object-fit: cover; object-position: top; display: block; border-radius: 8px; border: 0;" alt="Digital OOH">
                                </div>
                            </td>
                            <td width="168" align="center" style="padding: 0 4px 12px 4px; vertical-align: top;">
                                <div style="width: 168px; height: 280px; overflow: hidden; border-radius: 8px; background-color: #ffffff;">
                                    <img src="{img_retail}" width="168" height="280" style="width: 168px; height: 280px; object-fit: cover; object-position: top; display: block; border-radius: 8px; border: 0;" alt="Retail Media">
                                </div>
                            </td>
                        </tr>
                        <tr>
                            <td width="168" align="center" style="padding: 0 4px 0 4px; vertical-align: top;">
                                <div style="width: 168px; height: 280px; overflow: hidden; border-radius: 8px; background-color: #ffffff;">
                                    <img src="{img_transit}" width="168" height="280" style="width: 168px; height: 280px; object-fit: cover; object-position: top; display: block; border-radius: 8px; border: 0;" alt="Transit Media">
                                </div>
                            </td>
                            <td width="168" align="center" style="padding: 0 4px 0 4px; vertical-align: top;">
                                <div style="width: 168px; height: 280px; overflow: hidden; border-radius: 8px; background-color: #ffffff;">
                                    <img src="{img_airport}" width="168" height="280" style="width: 168px; height: 280px; object-fit: cover; object-position: top; display: block; border-radius: 8px; border: 0;" alt="Airport Media">
                                </div>
                            </td>
                            <td width="168" align="center" style="padding: 0 4px 0 4px; vertical-align: top;">
                                <div style="width: 168px; height: 280px; overflow: hidden; border-radius: 8px; background-color: #ffffff;">
                                    <img src="{img_international}" width="168" height="280" style="width: 168px; height: 280px; object-fit: cover; object-position: top; display: block; border-radius: 8px; border: 0;" alt="International Media">
                                </div>
                            </td>
                        </tr>
                    </table>
                    <div style="margin: 20px 0;">
                        หากทาง{closing_target} พอมีเวลาสะดวก พลอยขออนุญาตนัดหมายเข้าพบ หรือพูดคุยสั้นๆ ผ่าน Online Meeting ประมาณ <b>15-20 นาที</b> เพื่อนำเสนอ Media Plan และสิทธิพิเศษสำหรับปี 2026 ให้พิจารณาค่ะ
                    </div>
                    <table width="100%" border="0" cellpadding="0" cellspacing="0" style="background-color: #f0f9ff; border: 1.5px solid #0284c7; border-radius: 12px; margin-bottom: 20px;">
                        <tr>
                            <td align="center" style="padding: 18px;">
                                <p style="margin: 0 0 10px 0; font-size: 14px; font-weight: 800; color: #0369a1;">📁 PLAN B MEDIA PROFILE & CREDENTIAL 2026</p>
                                <a href="{drive_url}" target="_blank" style="display: inline-block; background-color: #0284c7; color: #ffffff; padding: 12px 26px; border-radius: 30px; font-weight: 700; text-decoration: none; font-size: 13.5px;">
                                    📂 คลิกเปิดดู Company Credential Folder (Google Drive) ➔
                                </a>
                            </td>
                        </tr>
                    </table>
                    <div style="margin-bottom: 20px;">
                        <a href="{mailto_reply}" style="display: inline-block; background-color: #0f172a; color: #ffffff; padding: 11px 24px; border-radius: 25px; font-weight: 700; text-decoration: none; font-size: 13px;">
                            ✉️ คลิกเพื่อติดต่อนัดหมาย / ตอบกลับอีเมล ➔
                        </a>
                    </div>
                    <img src="{img_footer_banner}" width="524" style="width: 524px; max-width: 524px; height: auto; border-radius: 8px; margin: 10px 0 16px 0; display: block; border: 1px solid #e2e8f0;" alt="Plan B Media Network Banner">
                    <div style="border-top: 1px solid #e2e8f0; padding-top: 18px; font-size: 13px; color: #475569; line-height: 1.6;">
                        ขอขอบคุณที่สละเวลาพิจารณาข้อมูล และหวังเป็นอย่างยิ่งว่าจะได้มีโอกาสร่วมงานกันนะคะ<br><br>
                        <div style="font-size: 14.5px; font-weight: 800; color: #0f172a; margin-bottom: 2px;">วิชญาดา (พลอย) | Account Executive I, Sales</div>
                        Plan B Media Public Company Limited<br>
                        📞 <b>{phone_num}</b> &nbsp;|&nbsp; ✉️ <a href="{mailto_reply}" style="color: #0284c7; text-decoration: none; font-weight: 700;">{sale_email}</a>
                    </div>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """


# 🎨 3. HTML CARD - EXCLUSIVE BILLBOARD CAMPAIGN (30% OFF + FREE PRODUCTION)
def build_exclusive_billboard_card_html(
    greeting_name,
    brand_display,
    sale_name,
    phone_num,
    sale_email,
    drive_url=EXCLUSIVE_CAMPAIGN_DRIVE_URL,
):
  brand_upper = brand_display.upper()
  return f"""
    <!DOCTYPE html>
    <html lang="th">
    <head><meta charset="UTF-8"></head>
    <body style="margin:0; padding:0; background-color:#f4f7fb;">
    <!-- PLAN B MEDIA EXCLUSIVE CAMPAIGN EMAIL CARD (OUTLOOK & GMAIL READY) -->
    <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#f4f7fb; padding:24px 12px; font-family:'Segoe UI', Tahoma, Arial, sans-serif;">
      <tr>
        <td align="center">
          <!-- Main Container (640px) -->
          <table width="640" cellpadding="0" cellspacing="0" border="0" style="max-width:640px; width:100%; background-color:#ffffff; border-radius:12px; overflow:hidden; border:1px solid #e2e8f0;">
            
            <!-- HEADER: Plan B Royal Blue -->
            <tr>
              <td style="background-color:#002D72; padding:32px 32px 28px 32px; color:#ffffff;">
                <table width="100%" cellpadding="0" cellspacing="0" border="0">
                  <tr>
                    <td style="font-size:12px; font-weight:700; letter-spacing:1.2px; color:#7CCDF7; text-transform:uppercase; padding-bottom:10px;">
                      PLAN B MEDIA &times; {brand_upper} &nbsp;|&nbsp; พ.ย. 2569 – มิ.ย. 2570
                    </td>
                  </tr>
                  <tr>
                    <td style="font-size:11px; font-weight:700; letter-spacing:1.5px; color:#00A3E0; text-transform:uppercase; padding-bottom:6px;">
                      SPECIAL OUT-OF-HOME PRIVILEGE
                    </td>
                  </tr>
                  <tr>
                    <td style="font-size:26px; font-weight:800; line-height:1.25; color:#ffffff; padding-bottom:18px;">
                      EXCLUSIVE BILLBOARD CAMPAIGN
                    </td>
                  </tr>
                  <tr>
                    <td style="background-color:#003B95; padding:16px 20px; border-radius:8px; font-size:14px; line-height:1.65; color:#EAF4FF;">
                      เรียน <strong style="color:#ffffff;">{greeting_name}</strong> ค่ะ<br>
                      ทาง <strong style="color:#ffffff;">Plan B Media</strong> ขอขอบพระคุณที่ไว้วางใจในสื่อโฆษณานอกบ้านของเราเสมอมา เพื่อสนับสนุนการเติบโตของ <strong style="color:#ffffff;">{brand_display}</strong> สู่สายตาผู้บริโภคคุณภาพและคนทำงานเมือง ขอมอบสิทธิพิเศษแคมเปญบิลบอร์ดช่วง <strong style="color:#ffffff;">พฤศจิกายน 2569 – มิถุนายน 2570</strong> ค่ะ
                    </td>
                  </tr>
                </table>
              </td>
            </tr>

            <!-- ACCENT BAR -->
            <tr>
              <td height="4" style="background-color:#00A3E0; font-size:0; line-height:0;">&nbsp;</td>
            </tr>

            <!-- 3 HIGHLIGHT CARDS -->
            <tr>
              <td style="padding:28px 24px 12px 24px; background-color:#ffffff;">
                <table width="100%" cellpadding="0" cellspacing="0" border="0">
                  <tr>
                    <!-- Card 1: Discount -->
                    <td width="32%" valign="top" style="background-color:#002D72; padding:20px 16px; border-radius:8px; color:#ffffff;">
                      <div style="font-size:11px; font-weight:700; letter-spacing:1px; color:#7CCDF7; margin-bottom:6px;">DISCOUNT</div>
                      <div style="font-size:28px; font-weight:800; color:#ffffff; line-height:1.1; margin-bottom:8px;">30% OFF</div>
                      <div style="font-size:13px; font-weight:700; color:#ffffff; margin-bottom:4px;">ส่วนลดค่าสื่อพิเศษ</div>
                      <div style="font-size:11px; line-height:1.45; color:#CBE3FF;">ส่วนลด 30% จากราคา Rate Card ปกติ</div>
                    </td>
                    
                    <td width="2%">&nbsp;</td>

                    <!-- Card 2: Production -->
                    <td width="32%" valign="top" style="background-color:#0057B8; padding:20px 16px; border-radius:8px; color:#ffffff;">
                      <div style="font-size:11px; font-weight:700; letter-spacing:1px; color:#BAE6FD; margin-bottom:6px;">PRODUCTION</div>
                      <div style="font-size:28px; font-weight:800; color:#ffffff; line-height:1.1; margin-bottom:8px;">FREE</div>
                      <div style="font-size:13px; font-weight:700; color:#ffffff; margin-bottom:4px;">ค่าผลิตชิ้นงาน 1 ครั้ง</div>
                      <div style="font-size:11px; line-height:1.45; color:#E0F2FE;">ภายใน 12 เดือน + ประกันภาพพิมพ์ 3 เดือน</div>
                    </td>

                    <td width="2%">&nbsp;</td>

                    <!-- Card 3: Nationwide -->
                    <td width="32%" valign="top" style="background-color:#F0F7FF; padding:20px 16px; border-radius:8px; color:#002D72;">
                      <div style="font-size:11px; font-weight:700; letter-spacing:1px; color:#0057B8; margin-bottom:6px;">NATIONWIDE</div>
                      <div style="font-size:28px; font-weight:800; color:#002D72; line-height:1.1; margin-bottom:8px;">230+</div>
                      <div style="font-size:13px; font-weight:700; color:#002D72; margin-bottom:4px;">ป้ายทำเลศักยภาพสูง</div>
                      <div style="font-size:11px; line-height:1.45; color:#475569;">กรุงเทพฯ ปริมณฑล และหัวเมืองใหญ่</div>
                    </td>
                  </tr>
                </table>
              </td>
            </tr>

            <!-- GOOGLE DRIVE CTA -->
            <tr>
              <td style="padding:12px 24px 24px 24px; background-color:#ffffff;">
                <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#F8FAFC; border-radius:8px; border:1px solid #e2e8f0;">
                  <tr>
                    <td style="padding:18px 20px;">
                      <table width="100%" cellpadding="0" cellspacing="0" border="0">
                        <tr>
                          <td valign="middle">
                            <div style="font-size:14px; font-weight:700; color:#002D72; margin-bottom:4px;">รายชื่อและตำแหน่งป้ายทั้งหมด (230+ ทำเล)</div>
                            <div style="font-size:12px; color:#64748B;">คลิกเพื่อเปิดดูรูปภาพทำเล ขนาดป้าย และพิกัดใน Google Drive</div>
                          </td>
                          <td align="right" valign="middle" style="padding-left:12px;">
                            <a href="{drive_url}" target="_blank" style="display:inline-block; background-color:#0057B8; color:#ffffff; font-size:13px; font-weight:700; text-decoration:none; padding:11px 18px; border-radius:6px; white-space:nowrap;">
                              ดูทำเลป้ายทั้งหมด &rarr;
                            </a>
                          </td>
                        </tr>
                      </table>
                    </td>
                  </tr>
                </table>
              </td>
            </tr>

            <!-- KEY TERMS -->
            <tr>
              <td style="padding:0 24px 28px 24px; background-color:#ffffff;">
                <div style="font-size:12px; font-weight:700; color:#002D72; margin-bottom:8px;">เงื่อนไขสำคัญของแคมเปญ:</div>
                <table width="100%" cellpadding="0" cellspacing="0" border="0" style="font-size:12px; line-height:1.6; color:#475569;">
                  <tr>
                    <td width="16" valign="top" style="color:#00A3E0; font-weight:bold;">&bull;</td>
                    <td style="padding-bottom:4px;">ระยะเวลาแคมเปญตั้งแต่ <strong>พฤศจิกายน 2569 – มิถุนายน 2570</strong> (สัญญาขั้นต่ำ 3 เดือน)</td>
                  </tr>
                  <tr>
                    <td width="16" valign="top" style="color:#00A3E0; font-weight:bold;">&bull;</td>
                    <td style="padding-bottom:4px;">สิทธิ์ <strong>ฟรีค่าผลิต 1 ครั้ง</strong> มอบให้ลูกค้าที่จองป้ายนั้นเป็นรายแรกของปี</td>
                  </tr>
                  <tr>
                    <td width="16" valign="top" style="color:#00A3E0; font-weight:bold;">&bull;</td>
                    <td>ราคาส่วนลด 30% ไม่รวมภาษีมูลค่าเพิ่ม และขึ้นอยู่กับสถานะป้ายว่าง ณ วันที่จอง</td>
                  </tr>
                </table>
              </td>
            </tr>

            <!-- FOOTER -->
            <tr>
              <td style="background-color:#F1F5F9; padding:20px 32px; font-size:13px; line-height:1.6; color:#334155;">
                หากสนใจทำเลใดเป็นพิเศษ สามารถแจ้งพลอยได้เลยนะคะ ยินดีเช็กสถานะคิวว่างและจัดทำใบเสนอราคาให้ค่ะ<br>
                <strong style="color:#002D72;">ขอบคุณค่ะ — {sale_name} (Plan B Media)</strong><br>
                <span style="font-size:12px; color:#64748B;">📞 {phone_num} &nbsp;|&nbsp; ✉️ <a href="mailto:{sale_email}" style="color:#0057B8; text-decoration:none;">{sale_email}</a></span>
              </td>
            </tr>

          </table>
        </td>
      </tr>
    </table>
    </body>
    </html>
    """


# 🤖 AI ENGINE (สมบูรณ์และปลอดภัย — ไม่เดาชื่อหรือเดาข้อมูลที่ไม่มีในชีต)
def run_ai_smart_match_and_pitch(target_row, index_hint=0):
  _, _, company_display, c_name, comp_name = resolve_greeting_and_company(
      target_row
  )

  extra_context = {
      str(k): str(v)
      for k, v in target_row.items()
      if pd.notna(v)
      and str(k).strip().lower()
      not in ["ส่งอีเมล?", "ที่มา", "email", "cc", "no", "ลำดับ"]
      and str(v).strip() not in ["", "-", "nan", "None"]
  }

  fallback_options = list(MEDIA_FOLDERS.keys()) or [
      "The 20",
      "Central Network [New Package]",
      "The Skyline",
      "rama 9 connected",
  ]
  fallback_media = fallback_options[index_hint % len(fallback_options)]
  req_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

  if not GEMINI_API_KEY:
    return (
        fallback_media,
        f"อ้างอิงสื่อ {fallback_media} สำหรับ {company_display} ตามข้อมูลที่มีในระบบ",
        (
            f"ขอแนะนำสื่อ {fallback_media} สำหรับ {company_display}"
            " เพื่อช่วยสร้างการรับรู้และเข้าถึงกลุ่มเป้าหมายตามบริบทของแบรนด์ค่ะ"
        ),
        {
            "timestamp": req_time,
            "source": "FALLBACK",
            "status": "No API Key",
        },
    )

  available_models = []
  try:
    list_url = (
        "https://generativelanguage.googleapis.com/v1beta/models"
        f"?key={GEMINI_API_KEY}"
    )
    res_models = requests.get(list_url, timeout=15)
    if res_models.status_code == 200:
      for m in res_models.json().get("models", []):
        if "generateContent" in m.get("supportedGenerationMethods", []):
          m_name = m.get("name", "").replace("models/", "")
          if m_name:
            available_models.append(m_name)
  except Exception:
    pass

  preferred_order = [
      "gemini-2.5-flash",
      "gemini-2.0-flash",
      "gemini-1.5-flash",
  ]
  selected_model = next(
      (p for p in preferred_order if p in available_models),
      available_models[0] if available_models else "gemini-2.5-flash",
  )

  media_catalog = {
      k: {"title": v.get("title", k), "description": v.get("description", "")}
      for k, v in MEDIA_FOLDERS.items()
  }

  prompt = f"""
คุณเป็นผู้ช่วยวิเคราะห์การจับคู่สื่อ OOH ของ Plan B Media
ห้ามเดาหรือสมมติข้อมูลที่ไม่ได้ระบุในข้อมูลลูกค้า
- ชื่อบริษัท/แบรนด์อ้างอิง: {company_display}
- ชื่อบริษัทในชีต: {comp_name or "ไม่ได้ระบุ"}
- ชื่อผู้ติดต่อในชีต: {c_name or "ไม่ได้ระบุ (ให้ใช้ชื่อบริษัทแทน)"}
- ข้อมูลอื่นๆ ในชีต: {json.dumps(extra_context, ensure_ascii=False)}
- ตัวเลือกสื่อ (ต้องเลือกจาก key เหล่านี้เท่านั้น): {json.dumps(media_catalog, ensure_ascii=False)}

ตอบกลับเป็น JSON เท่านั้น:
{{
  "media_key": "เลือก key ที่ตรงกับข้อมูลที่มีที่สุด",
  "pitch_summary": "สรุปเหตุผล 1 ประโยค โดยอ้างอิงเฉพาะข้อมูลที่มีจริง",
  "pitch_body": "ข้อความแนะนำสื่อสั้นๆ สุภาพ สำหรับ {company_display}"
}}
"""

  gen_url = (
      "https://generativelanguage.googleapis.com/v1beta/models/"
      f"{selected_model}:generateContent?key={GEMINI_API_KEY}"
  )
  payload = {
      "contents": [{"parts": [{"text": prompt}]}],
      "generationConfig": {"temperature": 0.2},
  }

  try:
    resp = requests.post(gen_url, json=payload, timeout=25)
    meta = {
        "timestamp": req_time,
        "model": selected_model,
        "http_status": resp.status_code,
        "source": "GEMINI_API",
    }
    if resp.status_code == 200:
      raw_text = (
          resp.json()
          .get("candidates", [{}])[0]
          .get("content", {})
          .get("parts", [{}])[0]
          .get("text", "")
          .strip()
      )
      cleaned = re.sub(
          r"^```(?:json)?\s*|\s*```$", "", raw_text, flags=re.IGNORECASE
      ).strip()
      parsed = json.loads(cleaned)

      chosen_media = str(parsed.get("media_key", "")).strip()
      if chosen_media not in MEDIA_FOLDERS:
        chosen_media = fallback_media

      pitch_summary = (
          str(parsed.get("pitch_summary", "")).strip()
          or f"แนะนำสื่อ {chosen_media} สำหรับ {company_display}"
      )
      pitch_body = (
          str(parsed.get("pitch_body", "")).strip()
          or (
              f"ขอแนะนำสื่อ {chosen_media} สำหรับ {company_display}"
              " ตามข้อมูลที่มีในระบบค่ะ"
          )
      )
      return chosen_media, pitch_summary, pitch_body, meta

    meta["error"] = resp.text[:200]
    return (
        fallback_media,
        f"แนะนำสื่อ {fallback_media} สำหรับ {company_display}",
        (
            f"ขอแนะนำสื่อ {fallback_media} สำหรับ {company_display}"
            " ตามข้อมูลสื่อที่มีในระบบค่ะ"
        ),
        meta,
    )
  except Exception as exc:
    return (
        fallback_media,
        f"แนะนำสื่อ {fallback_media} สำหรับ {company_display}",
        (
            f"ขอแนะนำสื่อ {fallback_media} สำหรับ {company_display}"
            " ตามข้อมูลสื่อที่มีในระบบค่ะ"
        ),
        {
            "timestamp": req_time,
            "model": selected_model,
            "source": "FALLBACK",
            "error": str(exc),
        },
    )


# ==========================================
# MORNING DIGEST (แจ้งเตือนตอนเช้าให้ผู้ดูแลเท่านั้น — ไม่ส่งเมลหาลูกค้า)
# ==========================================
def scan_customers_for_morning_update(df, max_update_items=25):
  """คัดรายชื่อที่ควรอัปเดตข้อมูลโดยยึดชื่อบริษัทเป็นหลัก ไม่อ้างข่าวสมมติ"""
  needs_update = []
  ready_items = []

  for idx, row in df.iterrows():
    rec = row.to_dict()
    _, _, company_display, c_name, comp_name = resolve_greeting_and_company(
        rec
    )
    email_val = str(
        rec.get("Email", rec.get("อีเมล", rec.get("E-mail", ""))) or ""
    ).strip()

    extra_notes = []
    for k, v in rec.items():
      k_low = str(k).strip().lower()
      val_str = str(v).strip() if pd.notna(v) else ""
      if k_low not in [
          "name",
          "ชื่อผู้ติดต่อ",
          "contact name",
          "ชื่อ",
          "contact",
          "company name",
          "ชื่อบริษัท",
          "company",
          "แบรนด์",
          "brand",
          "บริษัท",
          "email",
          "อีเมล",
          "e-mail",
          "no",
          "ลำดับ",
      ]:
        if val_str and val_str.lower() not in ["-", "none", "nan", "null"]:
          extra_notes.append(f"{k}: {val_str}")

    missing = []
    if not comp_name:
      missing.append("ชื่อบริษัท")
    if not email_val or "@" not in email_val:
      missing.append("อีเมล")
    if not extra_notes:
      missing.append("บริบท/หมวดธุรกิจในชีต")

    if missing:
      needs_update.append({
          "row_no": idx + 2,
          "company": company_display,
          "contact_status": c_name or "ใช้ชื่อบริษัทแทน",
          "email": email_val or "-",
          "missing": missing,
      })
    else:
      ready_items.append({
          "row_no": idx + 2,
          "company": company_display,
          "email": email_val,
          "context": " | ".join(extra_notes[:2]),
      })

  return needs_update[:max_update_items], ready_items[:10]


def build_morning_digest_report(df, run_date=None):
  run_date = run_date or datetime.now().strftime("%Y-%m-%d")
  needs_update, ready_items = scan_customers_for_morning_update(df)

  lines = [
      f"สรุปแจ้งเตือนประจำเช้าวันที่ {run_date}",
      (
          "โหมดปลอดภัย: รายงานนี้ส่งให้ผู้ดูแลเท่านั้น"
          " เพื่อแจ้งว่าควรอัปเดตข้อมูลรายใด และไม่มีการส่งอีเมลหาลูกค้า"
      ),
      "",
      f"1) รายชื่อที่ควรอัปเดตข้อมูลในชีต (พบ {len(needs_update)} รายการ):",
  ]
  if needs_update:
    for item in needs_update:
      lines.append(
          f"- แถว {item['row_no']}: {item['company']} | ผู้ติดต่อ:"
          f" {item['contact_status']} | อีเมล: {item['email']} -> ควรอัปเดต:"
          f" {', '.join(item['missing'])}"
      )
  else:
    lines.append("- ไม่พบรายการที่ขาดฟิลด์หลักในรอบนี้")

  lines.append("")
  lines.append("2) ตัวอย่างรายการที่มีข้อมูลพร้อมให้เข้าไปเปิดพรีวิวในแอป:")
  if ready_items:
    for item in ready_items:
      lines.append(
          f"- แถว {item['row_no']}: {item['company']} ({item['email']}) |"
          f" {item['context']}"
      )
  else:
    lines.append("- ไม่มีรายการเพิ่มเติม")

  return "\n".join(lines)


def send_morning_digest_to_admin(
    df, recipient_email=PLANB_EMAIL, run_date=None
):
  run_date = run_date or datetime.now().strftime("%Y-%m-%d")
  if not GMAIL_USER or not GMAIL_APP_PASS:
    raise ValueError("กรุณาตั้งค่า GMAIL_USER และ GMAIL_APP_PASS ก่อนส่ง")

  report_text = build_morning_digest_report(df, run_date=run_date)
  msg = MIMEText(report_text, "plain", "utf-8")
  msg["Subject"] = (
      f"[Plan B Morning Digest] รายการควรอัปเดตข้อมูลลูกค้า ({run_date})"
  )
  msg["From"] = formataddr(("Plan B Morning Digest", GMAIL_USER))
  msg["To"] = recipient_email

  with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
    server.login(GMAIL_USER, GMAIL_APP_PASS)
    server.sendmail(GMAIL_USER, [recipient_email], msg.as_string())

  return report_text


# ==========================================
# SMTP SENDER & MANUAL APPROVAL GATE (ต้องพรีวิวและติ๊กยืนยันก่อนส่งเสมอ)
# ==========================================
def send_html_email_via_smtp(
    recipient_email, subject_text, html_body, sender_name="Plan B Media"
):
  if not GMAIL_USER or not GMAIL_APP_PASS:
    raise ValueError("กรุณาตั้งค่า GMAIL_USER และ GMAIL_APP_PASS ก่อนส่ง")
  if not recipient_email or "@" not in str(recipient_email):
    raise ValueError("อีเมลผู้รับไม่ถูกต้อง")

  msg = MIMEMultipart("alternative")
  msg["Subject"] = subject_text
  msg["From"] = formataddr((sender_name, GMAIL_USER))
  msg["To"] = recipient_email
  msg.attach(MIMEText(html_body, "html", "utf-8"))

  with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
    server.login(GMAIL_USER, GMAIL_APP_PASS)
    server.sendmail(GMAIL_USER, [recipient_email], msg.as_string())


def render_preview_and_approval_gate(
    row_no, recipient_email, greeting_name, subject_text, html_body, sale_name
):
  st.markdown(f"### พรีวิวก่อนส่ง — แถวที่ {row_no} ({greeting_name})")
  st.caption(f"ผู้รับ: {recipient_email} | หัวข้อ: {subject_text}")
  st.components.v1.html(html_body, height=540, scrolling=True)

  confirm_key = f"approve_{row_no}_{recipient_email}_{subject_text[:25]}"
  checked = st.checkbox(
      "ฉันได้พรีวิวและตรวจสอบข้อมูลบริษัท รูปสื่อ และลิงก์เรียบร้อยแล้ว"
      " ยืนยันส่งเฉพาะรายการนี้",
      key=confirm_key,
  )

  if st.button(
      "ยืนยันส่งอีเมลฉบับนี้",
      key=f"send_btn_{row_no}_{recipient_email}_{subject_text[:25]}",
      disabled=not checked,
  ):
    send_html_email_via_smtp(
        recipient_email, subject_text, html_body, sender_name=sale_name
    )
    st.success(f"ส่งอีเมลไปยัง {recipient_email} เรียบร้อยแล้วค่ะ")


# ==========================================
# STREAMLIT UI
# ==========================================
st.title("📢 Plan B Media - Automation System Email")

with st.expander("⚙️ ข้อมูลผู้ส่ง & การตั้งค่าชีต / แจ้งเตือนตอนเช้า", expanded=False):
  sale_name = st.text_input("ชื่อ-นามสกุล ผู้ส่ง", value="วิชญาดา (พลอย)")
  phone_num = st.text_input("เบอร์โทรศัพท์", value="-")
  sale_email = st.text_input("อีเมลผู้ส่ง", value=PLANB_EMAIL)
  sheet_url = st.text_input("ลิงก์ Google Sheet", value=DEFAULT_SHEET_URL)
  digest_admin_email = st.text_input(
      "อีเมลรับแจ้งเตือนตอนเช้า (ผู้ดูแลเท่านั้น)", value=PLANB_EMAIL
  )

  if st.button("🔄 โหลดข้อมูลชีตล่าสุด"):
    st.cache_data.clear()
    st.rerun()

  if st.button("🌅 ทดสอบส่งอีเมลแจ้งเตือนรายการควรอัปเดตให้ผู้ดูแลตอนนี้"):
    try:
      df_test = load_sheet_dataframe(sheet_url)
      if df_test.empty:
        st.warning("ไม่พบข้อมูลในชีต")
      else:
        report_txt = send_morning_digest_to_admin(
            df_test, recipient_email=digest_admin_email
        )
        st.success(f"ส่งอีเมลแจ้งเตือนไปยัง {digest_admin_email} แล้วค่ะ")
        st.text_area("ข้อความที่ส่งไป", report_txt, height=220)
    except Exception as e:
      st.error(f"ส่งแจ้งเตือนไม่สำเร็จ: {e}")

try:
  df = load_sheet_dataframe(sheet_url)
except Exception as e:
  st.error(f"ไม่สามารถอ่านข้อมูลจาก Google Sheet ได้: {e}")
  df = pd.DataFrame()

if df.empty:
  st.info("กรุณาตรวจสอบสิทธิ์การเข้าถึงหรือลิงก์ Google Sheet ในส่วนตั้งค่า")
  st.stop()

# ตัวกรอง: ดูทั้งหมด หรือดูเฉพาะรายที่ควรอัปเดตข้อมูล
filter_mode = st.radio(
    "ตัวกรองรายชื่อจากชีต",
    ["ดูทั้งหมด", "เฉพาะรายชื่อที่ควรอัปเดตข้อมูล"],
    horizontal=True,
)

needs_update_list, _ = scan_customers_for_morning_update(df, max_update_items=len(df))
update_row_nos = {item["row_no"] for item in needs_update_list}

display_indices = []
for idx in range(len(df)):
  excel_row_no = idx + 2
  if filter_mode == "เฉพาะรายชื่อที่ควรอัปเดตข้อมูล" and excel_row_no not in update_row_nos:
    continue
  display_indices.append(idx)

if not display_indices:
  st.info("ไม่พบรายการตามตัวกรองที่เลือก")
  st.stop()

selected_idx = st.selectbox(
    "เลือกรายการลูกค้าเพื่อพรีวิวก่อนตัดสินใจส่ง",
    options=display_indices,
    format_func=lambda i: (
        f"[{i + 1}/{len(df)}] "
        f"{resolve_greeting_and_company(df.iloc[i].to_dict())[2]} "
        f"({'ควรอัปเดต' if (i + 2) in update_row_nos else 'ข้อมูลหลักครบ'})"
    ),
)

row_dict = df.iloc[selected_idx].to_dict()
greeting_name, closing_target, company_display, _, _ = (
    resolve_greeting_and_company(row_dict)
)
recipient_email = str(
    row_dict.get("Email", row_dict.get("อีเมล", row_dict.get("E-mail", "")))
    or ""
).strip()

mode = st.selectbox(
    "เลือกโหมดเทมเพลตอีเมล",
    ["New Media", "Credential", "Exclusive Billboard Campaign"],
)

if mode == "New Media":
  chosen_media, pitch_summary, pitch_body, ai_meta = (
      run_ai_smart_match_and_pitch(row_dict, index_hint=selected_idx)
  )
  media_key = st.selectbox(
      "สื่อ New Media ที่จับคู่/เลือกใช้",
      options=list(MEDIA_FOLDERS.keys()),
      index=(
          list(MEDIA_FOLDERS.keys()).index(chosen_media)
          if chosen_media in MEDIA_FOLDERS
          else 0
      ),
  )
  ai_pitch_input = st.text_area("ข้อความแนะนำ (แก้ไขได้ก่อนพรีวิว)", value=pitch_body)
  subject_text = MEDIA_FOLDERS[media_key]["subject"]
  html_body = build_new_media_card_html(
      media_key=media_key,
      greeting_name=greeting_name,
      closing_target=closing_target,
      sale_name=sale_name,
      phone_num=phone_num,
      ai_pitch=ai_pitch_input,
      sale_email=sale_email,
      is_cid=False,
  )
  st.caption(f"สถานะการจับคู่: {ai_meta.get('source')} | {pitch_summary}")
elif mode == "Credential":
  subject_text = "[Plan B Media] Company Credential 2026 — แนะนำสื่อ Out-of-Home"
  html_body = build_credential_card_html(
      greeting_name=greeting_name,
      closing_target=closing_target,
      sale_name=sale_name,
      phone_num=phone_num,
      sale_email=sale_email,
      drive_url=CREDENTIAL_DRIVE_URL_DEFAULT,
      is_cid=False,
  )
else:
  subject_text = (
      f"[Plan B Media] Exclusive Billboard Campaign × {company_display}"
      " (พ.ย. 2569 – มิ.ย. 2570)"
  )
  html_body = build_exclusive_billboard_card_html(
      greeting_name=greeting_name,
      brand_display=company_display,
      sale_name=sale_name,
      phone_num=phone_num,
      sale_email=sale_email,
      drive_url=EXCLUSIVE_CAMPAIGN_DRIVE_URL,
  )

render_preview_and_approval_gate(
    row_no=selected_idx + 2,
    recipient_email=recipient_email,
    greeting_name=greeting_name,
    subject_text=subject_text,
    html_body=html_body,
    sale_name=sale_name,
)
