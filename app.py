from datetime import datetime
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr
import json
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

# ==========================================
# CREDENTIALS & SECRETS
# ==========================================
PLANB_EMAIL = "wichayada.ph@planbmedia.co.th"
GMAIL_USER = st.secrets.get("GMAIL_USER", "ployployy05@gmail.com")
GMAIL_APP_PASS = st.secrets.get("EMAIL_PASSWORD", "rdscfamzjpofgscg").replace(
    " ", ""
)
GEMINI_API_KEY = st.secrets.get("GEMINI_API_KEY", "").strip()


def get_csv_url(sheet_url):
  try:
    sheet_id_match = re.search(r"/d/([a-zA-Z0-9-_]+)", sheet_url)
    sheet_id = sheet_id_match.group(1) if sheet_id_match else sheet_url
    gid_match = re.search(r"gid=([0-9]+)", sheet_url)
    gid = gid_match.group(1) if gid_match else "0"
    return f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}"
  except Exception:
    return None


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

  invalid_terms = ["-", "--", "none", "nan", "null", ""]
  if c_name.lower() in invalid_terms:
    c_name = ""
  if comp_name.lower() in invalid_terms:
    comp_name = ""

  return c_name, comp_name


def build_greeting_and_closing(c_name, comp_name):
  if c_name and comp_name:
    greeting_name = (
        f"คุณ{c_name} ({comp_name})"
        if not c_name.startswith("คุณ")
        else f"{c_name} ({comp_name})"
    )
    closing_target = (
        f"คุณ{c_name}" if not c_name.startswith("คุณ") else c_name
    )
  elif c_name:
    greeting_name = f"คุณ{c_name}" if not c_name.startswith("คุณ") else c_name
    closing_target = greeting_name
  elif comp_name:
    greeting_name = f"ทีมงาน {comp_name}"
    closing_target = comp_name
  else:
    greeting_name = "ลูกค้า"
    closing_target = "ลูกค้า"
  return greeting_name, closing_target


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
    <body style="margin:0; padding:16px 0; background-color:#f1f5f9; font-family:'Sukhumvit Set', Arial, sans-serif;">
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
                    <p style="margin: 0 0 8px 0;">หากทาง{closing_target} สนใจสื่อ {info['title']} หรือสอบถามข้อมูลแพ็กเกจเพิ่มเติม สามารถติดต่อได้ที่เบอร์ {phone_num} หรือตอบกลับอีเมลนี้ได้เลยค่ะ</p>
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
    <body style="margin: 0; padding: 16px 0; background-color: #f1f5f9; font-family: 'Sukhumvit Set', Arial, sans-serif;">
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
                                <div style="width: 168px; height: 220px; overflow: hidden; border-radius: 8px; background-color: #f8fafc; border: 1px solid #e2e8f0;">
                                    <img src="{img_classic}" width="168" height="220" style="width: 168px; height: 220px; object-fit: cover; object-position: top; display: block; border: 0;" alt="Classic Billboard">
                                </div>
                            </td>
                            <td width="168" align="center" style="padding: 0 4px 12px 4px; vertical-align: top;">
                                <div style="width: 168px; height: 220px; overflow: hidden; border-radius: 8px; background-color: #f8fafc; border: 1px solid #e2e8f0;">
                                    <img src="{img_digital}" width="168" height="220" style="width: 168px; height: 220px; object-fit: cover; object-position: top; display: block; border: 0;" alt="Digital OOH">
                                </div>
                            </td>
                            <td width="168" align="center" style="padding: 0 4px 12px 4px; vertical-align: top;">
                                <div style="width: 168px; height: 220px; overflow: hidden; border-radius: 8px; background-color: #f8fafc; border: 1px solid #e2e8f0;">
                                    <img src="{img_retail}" width="168" height="220" style="width: 168px; height: 220px; object-fit: cover; object-position: top; display: block; border: 0;" alt="Retail Media">
                                </div>
                            </td>
                        </tr>
                        <tr>
                            <td width="168" align="center" style="padding: 0 4px 0 4px; vertical-align: top;">
                                <div style="width: 168px; height: 220px; overflow: hidden; border-radius: 8px; background-color: #f8fafc; border: 1px solid #e2e8f0;">
                                    <img src="{img_transit}" width="168" height="220" style="width: 168px; height: 220px; object-fit: cover; object-position: top; display: block; border: 0;" alt="Transit Media">
                                </div>
                            </td>
                            <td width="168" align="center" style="padding: 0 4px 0 4px; vertical-align: top;">
                                <div style="width: 168px; height: 220px; overflow: hidden; border-radius: 8px; background-color: #f8fafc; border: 1px solid #e2e8f0;">
                                    <img src="{img_airport}" width="168" height="220" style="width: 168px; height: 220px; object-fit: cover; object-position: top; display: block; border: 0;" alt="Airport Media">
                                </div>
                            </td>
                            <td width="168" align="center" style="padding: 0 4px 0 4px; vertical-align: top;">
                                <div style="width: 168px; height: 220px; overflow: hidden; border-radius: 8px; background-color: #f8fafc; border: 1px solid #e2e8f0;">
                                    <img src="{img_international}" width="168" height="220" style="width: 168px; height: 220px; object-fit: cover; object-position: top; display: block; border: 0;" alt="International Media">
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
    <body style="margin:0; padding:16px 0; background-color:#f1f5f9; font-family:'Sukhumvit Set', Arial, sans-serif;">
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
                        สวัสดีค่ะ {sale_name} ขอจัดส่ง <b>Magnetic Report</b> {brand_line} เพื่อให้ทาง{closing_target} ใช้ประกอบการติดตามและประเมินผลแคมเปญสื่อโฆษณาค่ะ
                    </p>
                    <div style="background-color: #f0f9ff; border-left: 4px solid #0284c7; padding: 12px 16px; border-radius: 6px; margin-bottom: 18px; font-size: 14px; color: #0369a1;">
                        สามารถเปิดดูรายละเอียดรายงานฉบับเต็มได้จากลิงก์ด้านล่าง หากทาง{closing_target} ต้องการสอบถามข้อมูลเพิ่มเติมสามารถแจ้งได้ทันทีเลยค่ะ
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
          "มหาวิทยาลัย",
          "university",
      ]
  ):
    return (
        "rama 9 connected",
        (
            "จับคู่จากคำสำคัญในชื่อแบรนด์/ข้อมูลที่ปรากฏกลุ่มคลินิก/สุขภาพ/B2B/สถาบัน"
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
          "ฟู้ด",
          "เบเกอรี่",
          "bakery",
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
            "จับคู่จากคำสำคัญในชื่อแบรนด์/ข้อมูลที่ปรากฏกลุ่มค้าปลีก/ไลฟ์สไตล์/ความงาม/อาหาร"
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


def run_ai_smart_match_and_pitch(contact_name, company_name, index_hint=0):
  company_display = company_name or contact_name or "ลูกค้าทั่วไป"
  rule_media, rule_reason = match_media_by_brand_keywords(
      f"{contact_name} {company_display}"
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

  media_context = {
      k: v.get("description", "") for k, v in MEDIA_FOLDERS.items()
  }
  prompt = (
      "วิเคราะห์ชื่อแบรนด์และข้อมูลที่มีจริงเพื่อเลือกสื่อ OOH ของ Plan B Media"
      " ที่เหมาะสมที่สุด 1 รายการ\n"
      f"ชื่อผู้ติดต่อ: {contact_name or '-'}\n"
      f"ชื่อบริษัท/แบรนด์: {company_display}\n"
      f"รายการสื่อที่เลือกได้: {json.dumps(media_context, ensure_ascii=False)}\n"
      "กติกา:\n"
      "1. พิจารณาจากชื่อแบรนด์และข้อมูลที่ปรากฏจริงเท่านั้น ห้ามเดาข้อมูลที่ไม่มี\n"
      "2. ค่า selected_media ต้องตรงกับชื่อคีย์ในรายการสื่อเป๊ะๆ 1 ตัว\n"
      '3. ตอบกลับเป็น JSON เท่านั้น: {"selected_media": "...", "reason": "...",'
      ' "pitch": "ข้อความเกริ่นนำ 1-2 ประโยคที่อ้างอิงแบรนด์และสื่อที่เลือก"}'
  )

  model_candidates = ["gemini-2.5-flash", "gemini-2.0-flash"]
  last_error = "Unknown Error"

  for model_name in model_candidates:
    try:
      url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={GEMINI_API_KEY}"
      headers = {
          "Content-Type": "application/json",
          "x-goog-api-key": GEMINI_API_KEY,
      }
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
          headers=headers,
          method="POST",
      )
      with urllib.request.urlopen(req, timeout=20) as response:
        http_code = response.getcode()
        raw_response_str = response.read().decode("utf-8")
        raw_json_obj = json.loads(raw_response_str)
        res_json = json.loads(
            raw_json_obj["candidates"][0]["content"]["parts"][0]["text"]
        )
        s_media = res_json.get("selected_media", rule_media).strip()
        if s_media not in MEDIA_FOLDERS:
          s_media = rule_media

        reason = res_json.get("reason", "").strip() or rule_reason
        pitch = (
            res_json.get("pitch", "").strip()
            or f"ขอแนะนำสื่อ {s_media} สำหรับ {company_display} ค่ะ"
        )

        audit_evidence = {
            "timestamp": req_time,
            "http_status": http_code,
            "status_text": f"HTTP {http_code} OK (Success)",
            "model_used": model_name,
            "raw_google_response": raw_json_obj,
        }
        return s_media, reason, pitch, audit_evidence
    except Exception as e:
      last_error = f"[{model_name}] {str(e)}"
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


# 📎 HELPER FUNCTION: ดาวน์โหลดรูปภาพจาก GitHub เพื่อแนบแบบ CID
def attach_cid_image(msg_root, image_filename, cid_name):
  try:
    img_url = f"{GITHUB_RAW_BASE}{image_filename}"
    resp = requests.get(img_url, timeout=8)
    if resp.status_code == 200:
      mime_img = MIMEImage(resp.content)
      mime_img.add_header("Content-ID", f"<{cid_name}>")
      mime_img.add_header(
          "Content-Disposition", "inline", filename=image_filename
      )
      msg_root.attach(mime_img)
  except Exception:
    pass


# ==========================================
# SIDEBAR & STATE
# ==========================================
st.sidebar.title("⚙️ ข้อมูลผู้ส่ง (Plan B Media)")
user_name = st.sidebar.text_input(
    "ชื่อ-นามสกุล ผู้ส่ง", value="วิชญาดา (พลอย)"
)
user_email = st.sidebar.text_input(
    "อีเมลองค์กร (ผู้ส่งที่จะโชว์หน้าซอง)", value=PLANB_EMAIL
)
user_phone = st.sidebar.text_input("เบอร์โทรศัพท์", value="064-542-4441")

gmail_sender = st.sidebar.text_input("บัญชี Gmail ที่ใช้ส่ง", value=GMAIL_USER)
sender_password = st.sidebar.text_input(
    "Google App Password", value=GMAIL_APP_PASS, type="password"
)
sheet_url_input = st.sidebar.text_input(
    "Google Sheet URL", value=DEFAULT_SHEET_URL
)

app_mode = st.sidebar.selectbox(
    "เลือกประเภทอีเมลที่ต้องการส่ง:",
    [
        "1️⃣ New Media (เสนอขายแพ็กเกจสื่อเดิม)",
        "2️⃣ Credential (แนะนำตัวลูกค้าใหม่)",
        "3️⃣ Magnetic Report (รายงานสถิติ OOH ประจำเดือน)",
    ],
)

if "2️⃣" in app_mode:
  drive_url_input = st.sidebar.text_input(
      "ลิงก์ Google Drive (Credential)", value=CREDENTIAL_DRIVE_URL_DEFAULT
  )
elif "3️⃣" in app_mode:
  drive_url_input = st.sidebar.text_input(
      "ลิงก์ Google Drive (Magnetic Report)",
      value=MAGNETIC_REPORT_DRIVE_URL_DEFAULT,
  )
else:
  drive_url_input = ""

if "active_step" not in st.session_state:
  st.session_state.active_step = 1
if "recipients" not in st.session_state:
  st.session_state.recipients = []
if "editor_key" not in st.session_state:
  st.session_state.editor_key = 0
if "ai_results" not in st.session_state:
  st.session_state.ai_results = {}
if "raw_api_logs" not in st.session_state:
  st.session_state.raw_api_logs = {}
if "sheet_loaded_msg" not in st.session_state:
  st.session_state.sheet_loaded_msg = ""

st.title("📢 PLAN B MEDIA • AUTOMATION SYSTEM EMAIL")

step_cols = st.columns(3)
with step_cols[0]:
  if st.button(
      "STEP 01 : จัดการรายชื่อลูกค้า",
      use_container_width=True,
      type="primary" if st.session_state.active_step == 1 else "secondary",
  ):
    st.session_state.active_step = 1
    st.rerun()
with step_cols[1]:
  if st.button(
      "STEP 02 : เลือกเนื้อหา & พรีวิว",
      use_container_width=True,
      type="primary" if st.session_state.active_step == 2 else "secondary",
  ):
    st.session_state.active_step = 2
    st.rerun()
with step_cols[2]:
  if st.button(
      "STEP 03 : ยืนยันยอด & กดส่งอีเมล",
      use_container_width=True,
      type="primary" if st.session_state.active_step == 3 else "secondary",
  ):
    st.session_state.active_step = 3
    st.rerun()

st.divider()

# ==========================================
# STEP 01
# ==========================================
if st.session_state.active_step == 1:
  st.subheader("👥 STEP 01 : จัดการรายชื่อลูกค้าผู้รับ (รองรับ CC Email)")
  col1, col2 = st.columns([1, 1])
  with col1:
    if st.button("🔄 โหลดรายชื่อจาก Google Sheet Real-time"):
      csv_url = get_csv_url(sheet_url_input)
      if csv_url:
        df = pd.read_csv(csv_url).dropna(how="all")
        if "CC" not in df.columns:
          df["CC"] = ""
        st.session_state.recipients = [
            {"ส่งอีเมล?": True, "ที่มา": "Google Sheets", **row.to_dict()}
            for _, row in df.iterrows()
        ]
        st.session_state.editor_key += 1
        st.session_state.sheet_loaded_msg = (
            f"✅ ดึงรายชื่อสำเร็จ {len(st.session_state.recipients)} รายชื่อ!"
        )
    if st.session_state.sheet_loaded_msg:
      st.success(st.session_state.sheet_loaded_msg)

  with col2:
    nc = st.text_input("ชื่อบริษัท / แบรนด์")
    nn = st.text_input("ชื่อผู้ติดต่อ")
    ne = st.text_input("อีเมลผู้รับหลัก (To)")
    ncc = st.text_input("CC Email (ถ้ามี คั่นด้วยเครื่องหมายจุลภาค ,)")
    if st.button("➕ เพิ่มลูกค้ารายนี้"):
      if ne:
        st.session_state.recipients.append(
            {
                "ส่งอีเมล?": True,
                "ที่มา": "Manual",
                "Company Name": nc.strip(),
                "Name": nn.strip(),
                "Email": ne.strip(),
                "CC": ncc.strip(),
            }
        )
        st.session_state.editor_key += 1
        st.rerun()

  if st.session_state.recipients:
    edited_df = st.data_editor(
        pd.DataFrame(st.session_state.recipients),
        key=f"editor_{st.session_state.editor_key}",
        use_container_width=True,
    )
    st.session_state.recipients = edited_df.to_dict("records")

    st.markdown("**🗑️ เอาลูกค้ารายชื่อออกจากรายการ:**")
    remove_labels = []
    for i, r in enumerate(st.session_state.recipients):
      c_n, comp_n = extract_sheet_data(r)
      em_v = str(r.get("Email") or "").strip()
      disp_n = comp_n or c_n or "ไม่ระบุชื่อ"
      remove_labels.append((i, f"แถวที่ {i + 1}: {disp_n} ({em_v or '-'})"))

    col_rm1, col_rm2, col_rm3, col_rm4 = st.columns([2, 1, 1, 1])
    with col_rm1:
      rm_idx = st.selectbox(
          "เลือกรายชื่อที่ต้องการเอาออก",
          options=[x[0] for x in remove_labels],
          format_func=lambda idx_val: dict(remove_labels)[idx_val],
          label_visibility="collapsed",
      )
    with col_rm2:
      if st.button("🗑️ เอาลูกค้ารายนี้ออก", use_container_width=True):
        st.session_state.recipients.pop(rm_idx)
        st.session_state.editor_key += 1
        st.rerun()
    with col_rm3:
      if st.button("🧹 เอาแถวที่ไม่ได้ติ๊กออก", use_container_width=True):
        st.session_state.recipients = [
            r for r in st.session_state.recipients if r.get("ส่งอีเมล?") == True
        ]
        st.session_state.editor_key += 1
        st.rerun()
    with col_rm4:
      if st.button("❌ ล้างรายชื่อทั้งหมด", use_container_width=True):
        st.session_state.recipients = []
        st.session_state.ai_results = {}
        st.session_state.raw_api_logs = {}
        st.session_state.sheet_loaded_msg = ""
        st.session_state.editor_key += 1
        st.rerun()

# ==========================================
# STEP 02 : PREVIEW & AUDIT LOG
# ==========================================
elif st.session_state.active_step == 2:
  st.subheader(f"🖼️ STEP 02 : พรีวิวอีเมลโหมด [{app_mode}]")
  selected_targets = [
      r for r in st.session_state.recipients if r.get("ส่งอีเมล?") == True
  ]

  if not selected_targets:
    st.warning("⚠️ กรุณากลับไปเลือกรายชื่อลูกค้าใน STEP 01 ก่อนค่ะ")
  else:
    if "1️⃣" in app_mode:
      if st.button(
          "🤖 วิเคราะห์ & จับคู่สื่อจากชื่อแบรนด์ให้ทุกแบรนด์พร้อมกัน",
          type="primary",
      ):
        for idx, target in enumerate(selected_targets):
          c_name, comp_name = extract_sheet_data(target)
          s_media, r_reason, p_pitch, raw_log = run_ai_smart_match_and_pitch(
              c_name, comp_name or "ลูกค้า", idx
          )
          email_k = str(target.get("Email") or f"c_{idx}")
          st.session_state.ai_results[email_k] = {
              "media": s_media,
              "reason": r_reason,
              "pitch": p_pitch,
          }
          st.session_state.raw_api_logs[email_k] = raw_log
        st.success("✅ ประมวลผลเรียบร้อยแล้วค่ะ!")

    if st.session_state.raw_api_logs:
      with st.expander(
          "🔍 [Evidence for Audit] Real-time Gemini API / Matching Log",
          expanded=False,
      ):
        st.json(st.session_state.raw_api_logs)

    for idx, target in enumerate(selected_targets, 1):
      c_name, comp_name = extract_sheet_data(target)
      email_key = str(target.get("Email") or f"c_{idx-1}").strip()
      greeting_name, closing_target = build_greeting_and_closing(
          c_name, comp_name
      )
      brand_disp = comp_name or c_name or "ลูกค้า"

      if "1️⃣" in app_mode:
        if email_key not in st.session_state.ai_results:
          s_media, r_reason, p_pitch, raw_log = run_ai_smart_match_and_pitch(
              c_name, comp_name or "ลูกค้า", idx - 1
          )
          st.session_state.ai_results[email_key] = {
              "media": s_media,
              "reason": r_reason,
              "pitch": p_pitch,
          }
          st.session_state.raw_api_logs[email_key] = raw_log

        res_item = st.session_state.ai_results[email_key]
        media_keys = list(MEDIA_FOLDERS.keys())
        chosen_media = st.selectbox(
            f"[{idx}] {brand_disp} — เลือกสื่อที่เหมาะสม",
            options=media_keys,
            index=media_keys.index(res_item["media"])
            if res_item["media"] in media_keys
            else 0,
            key=f"media_sel_{idx}_{email_key}",
        )
        res_item["media"] = chosen_media
        res_item["pitch"] = st.text_area(
            f"[{idx}] {brand_disp} — ข้อความเกริ่นนำ",
            value=res_item["pitch"],
            height=70,
            key=f"pitch_txt_{idx}_{email_key}",
        )
        st.caption(f"เหตุผล: {res_item['reason']}")
        card_html = build_new_media_card_html(
            media_key=chosen_media,
            greeting_name=greeting_name,
            closing_target=closing_target,
            sale_name=user_name,
            phone_num=user_phone,
            ai_pitch=res_item["pitch"],
            sale_email=user_email,
            is_cid=False,
        )
      elif "2️⃣" in app_mode:
        card_html = build_credential_card_html(
            greeting_name=greeting_name,
            closing_target=closing_target,
            sale_name=user_name,
            phone_num=user_phone,
            sale_email=user_email,
            drive_url=drive_url_input or CREDENTIAL_DRIVE_URL_DEFAULT,
            is_cid=False,
        )
      else:
        card_html = build_magnetic_report_card_html(
            greeting_name=greeting_name,
            closing_target=closing_target,
            sale_name=user_name,
            phone_num=user_phone,
            sale_email=user_email,
            brand_display=brand_disp,
            drive_url=drive_url_input or MAGNETIC_REPORT_DRIVE_URL_DEFAULT,
        )

      with st.expander(
          f"📄 พรีวิวรายที่ {idx}: {greeting_name} ({email_key or 'ไม่ระบุอีเมล'})",
          expanded=(idx == 1),
      ):
        components.html(card_html, height=760, scrolling=True)

# ==========================================
# STEP 03 : ยืนยันยอด & กดส่งอีเมล
# ==========================================
else:
  st.subheader("✉️ STEP 03 : ยืนยันยอด & กดส่งอีเมล")
  selected_targets = [
      r for r in st.session_state.recipients if r.get("ส่งอีเมล?") == True
  ]

  if not selected_targets:
    st.warning("⚠️ ยังไม่มีรายชื่อที่เลือกส่งอีเมลใน STEP 01 ค่ะ")
  else:
    st.write(f"จำนวนรายชื่อที่เลือกไว้: **{len(selected_targets)}** รายการ")
    st.dataframe(
        pd.DataFrame(selected_targets), use_container_width=True, height=200
    )

    confirm_box = st.checkbox(
        f"ข้าพเจ้าได้ตรวจสอบรายชื่อผู้รับ ({len(selected_targets)} รายการ)"
        f" และเนื้อหาพรีวิวของโหมด [{app_mode}] เรียบร้อยแล้ว"
        " และยืนยันการส่งอีเมล"
    )

    if st.button(
        "🚀 ยืนยันและส่งอีเมลตามรายชื่อที่เลือก",
        type="primary",
        disabled=not confirm_box,
    ):
      sent_ok, sent_fail = 0, 0
      for idx, target in enumerate(selected_targets):
        to_addr = str(target.get("Email") or "").strip()
        if not to_addr:
          sent_fail += 1
          continue

        c_name, comp_name = extract_sheet_data(target)
        email_key = str(target.get("Email") or f"c_{idx}").strip()
        greeting_name, closing_target = build_greeting_and_closing(
            c_name, comp_name
        )
        brand_disp = comp_name or c_name or "ลูกค้า"
        cid_imgs = []

        if "1️⃣" in app_mode:
          res_item = st.session_state.ai_results.get(email_key)
          if not res_item:
            s_media, r_reason, p_pitch, _ = run_ai_smart_match_and_pitch(
                c_name, comp_name or "ลูกค้า", idx
            )
            res_item = {
                "media": s_media,
                "reason": r_reason,
                "pitch": p_pitch,
            }
          m_key = res_item["media"]
          subject_line = MEDIA_FOLDERS.get(m_key, MEDIA_FOLDERS["The 20"])[
              "subject"
          ]
          imgs = MEDIA_FOLDERS.get(m_key, MEDIA_FOLDERS["The 20"]).get(
              "images", ["the20_1.jpg", "the20_2.jpg", "the20_3.jpg"]
          )
          cid_imgs = [(img_f, f"media_img_{i}") for i, img_f in enumerate(imgs)]
          html_body = build_new_media_card_html(
              media_key=m_key,
              greeting_name=greeting_name,
              closing_target=closing_target,
              sale_name=user_name,
              phone_num=user_phone,
              ai_pitch=res_item["pitch"],
              sale_email=user_email,
              is_cid=True,
          )
        elif "2️⃣" in app_mode:
          subject_line = (
              "[Plan B Media] Company Credential 2026 —"
              " นำเสนอสื่อโฆษณานอกบ้าน"
          )
          cid_imgs = [
              ("Classic.png", "ooh_classic"),
              ("Digital.jpg", "ooh_digital"),
              ("Retail.jpg", "ooh_retail"),
              ("Transit.jpg", "ooh_transit"),
              ("Airport.jpg", "ooh_airport"),
              ("International.png", "ooh_international"),
              ("footer_banner.jpg", "ooh_footer_banner"),
          ]
          html_body = build_credential_card_html(
              greeting_name=greeting_name,
              closing_target=closing_target,
              sale_name=user_name,
              phone_num=user_phone,
              sale_email=user_email,
              drive_url=drive_url_input or CREDENTIAL_DRIVE_URL_DEFAULT,
              is_cid=True,
          )
        else:
          subject_line = f"[Plan B Media] Magnetic Report — {brand_disp}"
          html_body = build_magnetic_report_card_html(
              greeting_name=greeting_name,
              closing_target=closing_target,
              sale_name=user_name,
              phone_num=user_phone,
              sale_email=user_email,
              brand_display=brand_disp,
              drive_url=drive_url_input or MAGNETIC_REPORT_DRIVE_URL_DEFAULT,
          )

        try:
          msg_root = MIMEMultipart("related")
          msg_root["From"] = formataddr((user_name, gmail_sender))
          msg_root["To"] = to_addr
          msg_root["Reply-To"] = user_email
          cc_val = str(target.get("CC") or "").strip()
          rcpts = [to_addr]
          if cc_val:
            msg_root["Cc"] = cc_val
            rcpts.extend([x.strip() for x in cc_val.split(",") if x.strip()])
          msg_root["Subject"] = subject_line

          msg_alt = MIMEMultipart("alternative")
          msg_root.attach(msg_alt)
          msg_alt.attach(MIMEText(html_body, "html", "utf-8"))

          for fname, cid_id in cid_imgs:
            attach_cid_image(msg_root, fname, cid_id)

          with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=25) as server:
            server.login(gmail_sender, sender_password)
            server.sendmail(gmail_sender, rcpts, msg_root.as_string())
          sent_ok += 1
        except Exception:
          sent_fail += 1

      st.success(
          f"ดำเนินการเสร็จสิ้น — ส่งสำเร็จ {sent_ok} รายการ, ไม่สำเร็จ"
          f" {sent_fail} รายการ"
      )
