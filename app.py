from datetime import datetime
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr
import json
import os
import re
import smtplib
import urllib.request

import pandas as pd
import requests
import streamlit as st
import streamlit.components.v1 as components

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
MAGNETIC_REPORT_DRIVE_URL_DEFAULT = "https://drive.google.com/drive/folders/1BXs65eLHSH0RSmyC7JF0LneUlr7kaMrC"


def _get_secret_or_env(key, default=""):
  try:
    if key in st.secrets:
      return str(st.secrets[key])
  except Exception:
    pass
  return str(os.getenv(key, default))


# ==========================================
# CREDENTIALS & SECRETS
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


@st.cache_data(ttl=120)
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


# 🧼 HELPER FUNCTION: สกัดข้อมูลรายชื่อ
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


def extract_email_from_record(record):
  for k, v in record.items():
    key_str = str(k).strip().lower()
    val_str = str(v).strip() if pd.notna(v) else ""
    if any(t in key_str for t in ["email", "อีเมล", "e-mail", "mail"]) and val_str:
      match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", val_str)
      if match:
        return match.group(0)
  for _, v in record.items():
    val_str = str(v).strip() if pd.notna(v) else ""
    match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", val_str)
    if match:
      return match.group(0)
  return ""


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
                        สวัสดีค่ะ ขออนุญาตแนะนำตัว {sale_name} จาก บริษัท แพลนบี มีเดีย นะคะ<br><br>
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
                        หากทาง{closing_target} พอมีเวลาสะดวก ขออนุญาตนัดหมายเข้าพบ หรือพูดคุยสั้นๆ ผ่าน Online Meeting ประมาณ <b>15-20 นาที</b> เพื่อนำเสนอ Media Plan และสิทธิพิเศษสำหรับปี 2026 ให้พิจารณาค่ะ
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
                        <div style="font-size: 14.5px; font-weight: 800; color: #0f172a; margin-bottom: 2px;">{sale_name}</div>
                        Plan B Media Public Company Limited<br>
                        📞 <b>{phone_num}</b> &nbsp;|&nbsp; ✉️ <a href="{mailto_reply}" style="color: #0284c7; text-decoration: none; font-weight: 700;">{sale_email}</a>
                    </div>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """


# 🎨 3. HTML CARD - MAGNETIC REPORT MODE
def build_magnetic_report_card_html(
    greeting_name,
    closing_target,
    sale_name,
    phone_num,
    sale_email,
    brand_display="",
    drive_url=MAGNETIC_REPORT_DRIVE_URL_DEFAULT,
):
  mailto_reply = (
      f"mailto:{sale_email}?subject=[Magnetic Report] สอบถามข้อมูลรายงานเพิ่มเติม"
  )
  brand_line = (
      f"สำหรับ <b>{brand_display}</b>"
      if brand_display
      else "สำหรับแคมเปญของลูกค้า"
  )

  return f"""
    <!DOCTYPE html>
    <html lang="th">
    <head><meta charset="UTF-8"></head>
    <body style="margin:0; padding:20px 0; background-color:#f1f5f9; font-family:'Sukhumvit Set', Arial, sans-serif;">
        <table align="center" border="0" cellpadding="0" cellspacing="0" width="100%" style="max-width: 600px; background-color: #ffffff; border-radius: 16px; overflow: hidden; border: 1px solid #e2e8f0; box-shadow: 0 4px 15px rgba(0,0,0,0.05);">
            <tr>
                <td style="padding: 22px 30px; background: #0f172a;">
                    <table border="0" cellpadding="0" cellspacing="0" width="100%">
                        <tr>
                            <td style="font-size: 22px; font-weight: 800; color: #ffffff;">Plan•B <span style="font-size: 11px; color: #38bdf8; font-weight: 700; letter-spacing: 1px;">MEDIA</span></td>
                            <td align="right" style="font-size: 11px; font-weight: 700; color: #94a3b8; text-transform: uppercase;">MAGNETIC REPORT</td>
                        </tr>
                    </table>
                </td>
            </tr>
            <tr>
                <td style="padding: 26px 30px 18px 30px; font-size: 15px; line-height: 1.65; color: #334155;">
                    <p style="margin: 0 0 12px 0; font-size: 16px; font-weight: 700; color: #0f172a;">เรียน {greeting_name}</p>
                    <p style="margin: 0 0 14px 0;">
                        สวัสดีค่ะ {sale_name} ขอจัดส่ง <b>Magnetic Report</b> {brand_line} เพื่อให้{closing_target} ใช้ประกอบการติดตามและประเมินผลแคมเปญสื่อโฆษณาค่ะ
                    </p>
                    <div style="background-color: #f0f9ff; border-left: 4px solid #0284c7; padding: 12px 16px; border-radius: 6px; margin-bottom: 18px; font-size: 14px; color: #0369a1;">
                        สามารถเปิดดูรายละเอียดรายงานฉบับเต็มได้จากลิงก์ด้านล่าง หาก{closing_target} ต้องการสอบถามข้อมูลเพิ่มเติมสามารถแจ้งได้ทันทีเลยค่ะ
                    </div>
                    <table border="0" cellpadding="0" cellspacing="0" align="center" style="margin: 18px auto;">
                        <tr>
                            <td align="center" style="background-color: #0056b3; border-radius: 30px;">
                                <a href="{drive_url}" target="_blank" style="display: inline-block; padding: 13px 28px; font-size: 14px; font-weight: 700; color: #ffffff; text-decoration: none;">
                                    📊 คลิกเปิดดู Magnetic Report (Google Drive) ➔
                                </a>
                            </td>
                        </tr>
                    </table>
                    <div style="margin-top: 16px;">
                        <a href="{mailto_reply}" style="display: inline-block; background-color: #0f172a; color: #ffffff; padding: 10px 22px; border-radius: 25px; font-weight: 700; text-decoration: none; font-size: 13px;">
                            ✉️ คลิกเพื่อติดต่อกลับ / สอบถามข้อมูลเพิ่มเติม ➔
                        </a>
                    </div>
                </td>
            </tr>
            <tr>
                <td style="padding: 20px 30px; background-color: #f8fafc; border-top: 1px solid #f1f5f9; font-size: 13px; color: #475569; line-height: 1.55;">
                    <p style="margin: 0; font-weight: 700; color: #0f172a;">{sale_name} | {phone_num}<br><a href="mailto:{sale_email}" style="color: #0056b3; text-decoration: none;">{sale_email}</a></p>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """


# ==========================================
# BRAND KEYWORD MATCHING & GEMINI AI ENGINE
# ==========================================
def match_media_by_brand_keywords(brand_text):
  text = str(brand_text).lower()
  if any(
      k in text
      for k in [
          "คลินิก",
          "clinic",
          "โรงพยาบาล",
          "hospital",
          "ฟาร์มา",
          "pharma",
          "ยา",
          "med",
          "ทันตกรรม",
          "dental",
          "ออฟฟิศ",
          "office",
          "b2b",
          "สถาบัน",
          "academy",
          "school",
      ]
  ):
    return (
        "rama 9 connected",
        (
            "จับคู่จากคำสำคัญในชื่อแบรนด์/ข้อมูลที่ปรากฏกลุ่มคลินิก/สุขภาพ/B2B"
            " เข้ากับทำเล CBD พระราม 9"
        ),
    )
  if any(
      k in text
      for k in [
          "แฟชั่น",
          "fashion",
          "สกินแคร์",
          "skincare",
          "เครื่องสำอาง",
          "cosmetic",
          "คอสเม",
          "รองเท้า",
          "sneaker",
          "สนีกเกอร์",
          "อาหาร",
          "food",
          "ซุปเปอร์ฟู้ด",
          "superfood",
          "สปา",
          "spa",
          "บิวตี้",
          "beauty",
          "retail",
          "ร้าน",
      ]
  ):
    return (
        "Central Network [New Package]",
        (
            "จับคู่จากคำสำคัญในชื่อแบรนด์/ข้อมูลที่ปรากฏกลุ่มค้าปลีก/ไลฟ์สไตล์/ความงาม"
            " เข้ากับสื่อในห้าง Central Network"
        ),
    )
  if any(
      k in text
      for k in [
          "โรงแรม",
          "hotel",
          "ท่องเที่ยว",
          "travel",
          "สายการบิน",
          "airline",
          "อสังหา",
          "property",
          "estate",
          "ลักชัวรี",
          "luxury",
          "จิวเวลรี่",
          "jewelry",
          "ทอง",
          "gold",
          "บูลเลียน",
          "bullion",
          "พรีเมียม",
          "premium",
      ]
  ):
    return (
        "The Skyline",
        (
            "จับคู่จากคำสำคัญในชื่อแบรนด์/ข้อมูลที่ปรากฏกลุ่มพรีเมียม/ท่องเที่ยว/สินทรัพย์มูลค่าสูง"
            " เข้ากับสื่อ The Skyline"
        ),
    )
  return (
      "The 20",
      (
          "จับคู่ตามชื่อแบรนด์ระดับองค์กร/ทั่วไป เข้ากับสื่อหลัก The 20"
          " (กรุณาตรวจสอบในหน้า Preview)"
      ),
  )


def run_ai_smart_match_and_pitch(target_row, index_hint=0):
  _, _, company_display, _, _ = resolve_greeting_and_company(target_row)

  extra_context = {
      str(k): str(v)
      for k, v in target_row.items()
      if pd.notna(v)
      and str(k).strip().lower()
      not in ["ส่งอีเมล?", "ที่มา", "email", "cc", "no", "ลำดับ"]
      and str(v).strip() not in ["", "-", "nan", "None"]
  }

  rule_media, rule_reason = match_media_by_brand_keywords(
      f"{company_display} {' '.join(extra_context.values())}"
  )
  req_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

  if not GEMINI_API_KEY:
    return (
        rule_media,
        rule_reason,
        (
            f"ขอแนะนำสื่อโฆษณา {rule_media} สำหรับ {company_display}"
            " เพื่อช่วยสร้างการรับรู้แบรนด์ตามข้อมูลที่มีอยู่ค่ะ"
        ),
        {
            "timestamp": req_time,
            "source": "KEYWORD_MATCH",
            "status": "No API Key",
        },
    )

  media_catalog = {k: v["description"] for k, v in MEDIA_FOLDERS.items()}
  prompt = (
      "วิเคราะห์ชื่อแบรนด์และข้อมูลที่มีจริงในชีตเพื่อเลือกสื่อ OOH ของ Plan B"
      " Media ที่เหมาะสมที่สุด 1 รายการ\n"
      f"ชื่อแบรนด์/บริษัท: {company_display}\n"
      f"ข้อมูลเพิ่มเติมจากชีต: {json.dumps(extra_context, ensure_ascii=False)}\n"
      f"รายการสื่อที่เลือกได้: {json.dumps(media_catalog, ensure_ascii=False)}\n"
      "กติกา:\n"
      "1. พิจารณาจากชื่อแบรนด์และข้อมูลที่ปรากฏจริงเท่านั้น ห้ามเดาข้อมูลที่ไม่มี\n"
      "2. ค่า selected_media ต้องตรงกับชื่อคีย์ในรายการสื่อเป๊ะๆ 1 ตัว\n"
      '3. ตอบกลับเป็น JSON เท่านั้น: {"selected_media": "...", "reason": "...",'
      ' "pitch": "ข้อความเกริ่นนำ 1-2 ประโยคที่อ้างอิงแบรนด์และสื่อที่เลือก"}'
  )

  model_candidates = ["gemini-2.5-flash", "gemini-2.0-flash"]
  last_error = ""

  for model_name in model_candidates:
    try:
      url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={GEMINI_API_KEY}"
      payload = {
          "contents": [{"parts": [{"text": prompt}]}],
          "generationConfig": {
              "response_mime_type": "application/json",
              "temperature": 0.2,
          },
      }
      req = urllib.request.Request(
          url,
          data=json.dumps(payload).encode("utf-8"),
          headers={"Content-Type": "application/json"},
          method="POST",
      )
      with urllib.request.urlopen(req, timeout=20) as resp:
        http_code = resp.getcode()
        raw_obj = json.loads(resp.read().decode("utf-8"))

      text_out = raw_obj["candidates"][0]["content"]["parts"][0]["text"]
      parsed = json.loads(text_out)
      selected = parsed.get("selected_media", "").strip()
      if selected not in MEDIA_FOLDERS:
        selected = rule_media

      reason = parsed.get("reason", "").strip() or rule_reason
      pitch = (
          parsed.get("pitch", "").strip()
          or f"ขอแนะนำสื่อ {selected} สำหรับ {company_display} ค่ะ"
      )

      return (
          selected,
          reason,
          pitch,
          {
              "timestamp": req_time,
              "source": "GEMINI_API",
              "http_status": http_code,
              "model_used": model_name,
              "raw_google_response": raw_obj,
          },
      )
    except Exception as e:
      last_error = str(e)
      continue

  return (
      rule_media,
      f"{rule_reason} (ใช้ผลจับคู่จากชื่อแบรนด์เมื่อเรียก API ไม่สำเร็จ)",
      (
          f"ขอแนะนำสื่อโฆษณา {rule_media} สำหรับ {company_display}"
          " เพื่อช่วยสร้างการรับรู้แบรนด์ตามข้อมูลที่มีอยู่ค่ะ"
      ),
      {
          "timestamp": req_time,
          "source": "KEYWORD_MATCH",
          "status": f"API Fallback: {last_error}",
      },
  )


# ==========================================
# EMAIL SENDER (SMTP)
# ==========================================
def attach_image_from_github(msg, filename, cid_name):
  try:
    img_url = f"{GITHUB_RAW_BASE}{filename}"
    resp = requests.get(img_url, timeout=10)
    if resp.status_code == 200:
      mime_img = MIMEImage(resp.content)
      mime_img.add_header("Content-ID", f"<{cid_name}>")
      mime_img.add_header(
          "Content-Disposition", "inline", filename=filename
      )
      msg.attach(mime_img)
  except Exception:
    pass


def send_html_email(
    to_email,
    subject,
    html_body,
    sale_name,
    sale_email,
    cid_images=None,
):
  if not GMAIL_USER or not GMAIL_APP_PASS:
    return False, "ยังไม่ได้ตั้งค่า GMAIL_USER หรือ EMAIL_PASSWORD"

  try:
    msg = MIMEMultipart("related")
    msg["From"] = formataddr((sale_name, GMAIL_USER))
    msg["To"] = to_email
    msg["Reply-To"] = sale_email
    msg["Subject"] = subject

    msg_alt = MIMEMultipart("alternative")
    msg.attach(msg_alt)
    msg_alt.attach(MIMEText(html_body, "html", "utf-8"))

    if cid_images:
      for filename, cid_name in cid_images:
        attach_image_from_github(msg, filename, cid_name)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=25) as server:
      server.login(GMAIL_USER, GMAIL_APP_PASS)
      server.sendmail(GMAIL_USER, [to_email], msg.as_string())

    return True, "ส่งอีเมลสำเร็จ"
  except Exception as e:
    return False, str(e)


# ==========================================
# STREAMLIT UI
# ==========================================
st.title("📢 Plan B Media - Communication Automation System")
st.caption(
    "โหมด New Media, Credential และ Magnetic Report พร้อมหน้าพรีวิว"
    " และกล่องติ๊กยืนยันก่อนส่ง"
)

with st.sidebar:
  st.header("⚙️ การตั้งค่าระบบและผู้ส่ง")
  sheet_url = st.text_input("ลิงก์ Google Sheets รายชื่อ", value=DEFAULT_SHEET_URL)
  if st.button("🔄 รีเฟรชข้อมูลจากชีต"):
    st.cache_data.clear()
    st.rerun()

  st.divider()
  app_mode = st.selectbox(
      "เลือกโหมดการสื่อสาร",
      ["New Media", "Credential", "Magnetic Report"],
  )

  sale_name = st.text_input(
      "ชื่อผู้ส่ง (Sale name)", value="วิชญาดา (พลอย) | Account Executive I"
  )
  phone_num = st.text_input("เบอร์โทรศัพท์", value="08x-xxx-xxxx")
  sale_email = st.text_input("อีเมลตอบกลับ (Reply-To)", value=PLANB_EMAIL)

  if app_mode == "Credential":
    drive_url_input = st.text_input(
        "ลิงก์ Google Drive (Credential)", value=CREDENTIAL_DRIVE_URL_DEFAULT
    )
  elif app_mode == "Magnetic Report":
    drive_url_input = st.text_input(
        "ลิงก์ Google Drive (Magnetic Report)",
        value=MAGNETIC_REPORT_DRIVE_URL_DEFAULT,
    )
  else:
    drive_url_input = ""

  st.divider()
  st.caption(
      "สถานะ Gemini API: พร้อมใช้งาน"
      if GEMINI_API_KEY
      else "สถานะ Gemini API: ใช้โหมดจับคู่จากชื่อแบรนด์ (ไม่ตั้งคีย์)"
  )

# STEP 01: LOAD DATA
st.subheader("STEP 01: รายชื่อลูกค้าจาก Google Sheets")
try:
  df = load_sheet_dataframe(sheet_url)
except Exception as e:
  st.error(f"ไม่สามารถโหลดข้อมูลจาก Google Sheets ได้: {e}")
  st.stop()

if df.empty:
  st.warning("ไม่พบข้อมูลใน Google Sheets หรือชีตว่างเปล่า")
  st.stop()

st.dataframe(df, use_container_width=True, height=220)

record_options = []
for idx, row in df.iterrows():
  _, _, comp_disp, c_n, comp_n = resolve_greeting_and_company(row)
  em = extract_email_from_record(row)
  label = f"แถวที่ {idx + 1}: {comp_disp}"
  if c_n and comp_n:
    label = f"แถวที่ {idx + 1}: {comp_n} ({c_n})"
  if em:
    label += f" — {em}"
  record_options.append((idx, label))

selected_idx = st.selectbox(
    "เลือกรายชื่อลูกค้าเพื่อตรวจสอบและพรีวิว",
    options=[x[0] for x in record_options],
    format_func=lambda i: dict(record_options)[i],
)

target_row = df.loc[selected_idx]
greeting_name, closing_target, company_display, _, _ = (
    resolve_greeting_and_company(target_row)
)
default_to_email = extract_email_from_record(target_row)

# STEP 02: MATCHING & CONTENT PREPARATION
st.subheader(f"STEP 02: เตรียมเนื้อหาโหมด {app_mode}")

ai_meta = {}
selected_media_key = "The 20"
ai_reason = ""
ai_pitch = ""

if app_mode == "New Media":
  matched_media, matched_reason, matched_pitch, ai_meta = (
      run_ai_smart_match_and_pitch(target_row, index_hint=int(selected_idx))
  )
  media_keys = list(MEDIA_FOLDERS.keys())
  default_media_idx = (
      media_keys.index(matched_media) if matched_media in media_keys else 0
  )

  col_m1, col_m2 = st.columns([1, 2])
  with col_m1:
    selected_media_key = st.selectbox(
        "สื่อที่จับคู่จากชื่อแบรนด์/ข้อมูลในชีต (ปรับแก้ได้)",
        options=media_keys,
        index=default_media_idx,
    )
  with col_m2:
    st.info(f"เหตุผลการจับคู่: {matched_reason}")

  ai_pitch = st.text_area(
      "ข้อความเกริ่นนำ (ตรวจสอบก่อนส่ง)",
      value=matched_pitch,
      height=80,
  )
  default_subject = MEDIA_FOLDERS[selected_media_key]["subject"]
  html_preview = build_new_media_card_html(
      media_key=selected_media_key,
      greeting_name=greeting_name,
      closing_target=closing_target,
      sale_name=sale_name,
      phone_num=phone_num,
      ai_pitch=ai_pitch,
      sale_email=sale_email,
      is_cid=False,
  )

  with st.expander("🔍 หลักฐานการประมวลผล (Evidence / Log) สำหรับ Audit"):
    st.json(ai_meta)

elif app_mode == "Credential":
  default_subject = (
      "[Plan B Media] Company Credential 2026 — นำเสนอสื่อโฆษณานอกบ้าน"
  )
  html_preview = build_credential_card_html(
      greeting_name=greeting_name,
      closing_target=closing_target,
      sale_name=sale_name,
      phone_num=phone_num,
      sale_email=sale_email,
      drive_url=drive_url_input or CREDENTIAL_DRIVE_URL_DEFAULT,
      is_cid=False,
  )

else:  # Magnetic Report
  default_subject = f"[Plan B Media] Magnetic Report — {company_display}"
  html_preview = build_magnetic_report_card_html(
      greeting_name=greeting_name,
      closing_target=closing_target,
      sale_name=sale_name,
      phone_num=phone_num,
      sale_email=sale_email,
      brand_display=company_display,
      drive_url=drive_url_input or MAGNETIC_REPORT_DRIVE_URL_DEFAULT,
  )

# STEP 03: PREVIEW & MANUAL APPROVAL GATE
st.subheader("STEP 03: พรีวิวอีเมลและยืนยันก่อนส่ง")

col_s1, col_s2 = st.columns([1, 2])
with col_s1:
  to_email_input = st.text_input(
      "อีเมลผู้รับปลายทาง (To)", value=default_to_email
  )
with col_s2:
  subject_input = st.text_input("หัวข้ออีเมล (Subject)", value=default_subject)

components.html(html_preview, height=680, scrolling=True)

st.divider()
confirm_send = st.checkbox(
    f"ข้าพเจ้าได้ตรวจสอบข้อมูลผู้รับ ({to_email_input or 'ยังไม่ระบุ'}) และเนื้อหาพรีวิวของโหมด {app_mode} เรียบร้อยแล้ว และยืนยันการส่งอีเมล"
)

if st.button(
    "✉️ ส่งอีเมล",
    type="primary",
    disabled=not confirm_send,
):
  if not to_email_input.strip():
    st.error("กรุณาระบุอีเมลผู้รับปลายทางก่อนส่ง")
  else:
    cid_list = None
    final_html = html_preview
    if app_mode == "New Media":
      imgs = MEDIA_FOLDERS[selected_media_key].get(
          "images", ["the20_1.jpg", "the20_2.jpg", "the20_3.jpg"]
      )
      cid_list = [(img_name, f"media_img_{i}") for i, img_name in enumerate(imgs)]
      final_html = build_new_media_card_html(
          media_key=selected_media_key,
          greeting_name=greeting_name,
          closing_target=closing_target,
          sale_name=sale_name,
          phone_num=phone_num,
          ai_pitch=ai_pitch,
          sale_email=sale_email,
          is_cid=True,
      )
    elif app_mode == "Credential":
      cid_list = [
          ("Classic.png", "ooh_classic"),
          ("Digital.jpg", "ooh_digital"),
          ("Retail.jpg", "ooh_retail"),
          ("Transit.jpg", "ooh_transit"),
          ("Airport.jpg", "ooh_airport"),
          ("International.png", "ooh_international"),
          ("footer_banner.jpg", "ooh_footer_banner"),
      ]
      final_html = build_credential_card_html(
          greeting_name=greeting_name,
          closing_target=closing_target,
          sale_name=sale_name,
          phone_num=phone_num,
          sale_email=sale_email,
          drive_url=drive_url_input or CREDENTIAL_DRIVE_URL_DEFAULT,
          is_cid=True,
      )

    with st.spinner("กำลังส่งอีเมล..."):
      ok, info_msg = send_html_email(
          to_email=to_email_input.strip(),
          subject=subject_input.strip(),
          html_body=final_html,
          sale_name=sale_name,
          sale_email=sale_email,
          cid_images=cid_list,
      )
    if ok:
      st.success(f"ส่งอีเมลไปยัง {to_email_input.strip()} เรียบร้อยแล้ว")
    else:
      st.error(f"ส่งอีเมลไม่สำเร็จ: {info_msg}")
