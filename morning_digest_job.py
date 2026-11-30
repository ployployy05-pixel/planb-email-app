from app import PLANB_EMAIL, DEFAULT_SHEET_URL, load_sheet_dataframe, send_morning_digest_to_admin


def main():
  df = load_sheet_dataframe(DEFAULT_SHEET_URL)
  if df.empty:
    print("ไม่พบข้อมูลจาก Google Sheet")
    return
  report = send_morning_digest_to_admin(df, recipient_email=PLANB_EMAIL)
  print("ส่งแจ้งเตือนตอนเช้าสำเร็จ:\n")
  print(report)


if __name__ == "__main__":
  main()
