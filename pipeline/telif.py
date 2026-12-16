"""Yayin ONCESI telif engeli kontrolu (kullanici karari 2026-12-17).

Neden: kliplerin icindeki muzikler Content ID hak talebi aliyor. Talep videoyu
bir ulkede ENGELLIYORSA YouTube Data API bunu contentDetails.regionRestriction
ile gosteriyor; engellemeyen (sadece gelir alan) talepler API'de GORUNMUYOR,
onlar icin tek care yukleme oncesi muzik filtresi (bkz. muzik.py).

Olcum (2026-12-17, son 150 video): 13 engel vardi, HEPSI Rusya/Belarus'ta
(bir tanesinde ek olarak Israil). Kanalin izleyicisi ABD agirlikli ve Rusya'da
YouTube reklam geliri zaten yok. O yuzden sadece ONEMLI bir ulkede engel
varsa video degistirilir (kullanici karari 1a); yalniz RU/BY engelleri icin
iyi bir video silinmez.

GUVENLIK: sil() SADECE hala gizli ve yayin saati gelecekte olan videoyu
siler. Yayinlanmis bir videoya (izlenmesi olan) asla dokunulmaz.
"""
import os
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN_PATH = os.path.join(HERE, ".credentials", "token.json")

# Bu ulkelerdeki engel videoyu degistirmeye DEGMEZ: izleyici yok ve/veya
# YouTube reklam geliri yok (Rusya 2022'den beri, digerleri yaptirim altinda).
ONEMSIZ_ULKELER = {"RU", "BY", "KP", "IR", "CU", "SY"}


def _youtube():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    creds = Credentials.from_authorized_user_file(TOKEN_PATH)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        with open(TOKEN_PATH, "w") as f:
            f.write(creds.to_json())
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def onemli_engel(region_restriction):
    """regionRestriction -> onemli ulke kodlari (bos set = sorun yok).

    'allowed' listesi varsa video listede OLMAYAN her yerde engelli demektir;
    bu her zaman onemli sayilir."""
    rr = region_restriction or {}
    if rr.get("allowed") is not None:
        return {"*ALLOWED_ONLY*"}
    return set(rr.get("blocked") or []) - ONEMSIZ_ULKELER


def durumlar(video_ids):
    """{video_id: {"engel": set, "tum_engel": list, "gizli_ve_bekliyor": bool}}.
    Silinmis/bulunamayan video sonucta yer almaz."""
    ids = [v for v in video_ids if v]
    if not ids:
        return {}
    yt = _youtube()
    simdi = datetime.now(timezone.utc)
    sonuc = {}
    for k in range(0, len(ids), 50):
        r = yt.videos().list(part="contentDetails,status",
                             id=",".join(ids[k:k + 50])).execute()
        for v in r.get("items", []):
            rr = v["contentDetails"].get("regionRestriction")
            st = v.get("status") or {}
            pub = st.get("publishAt")
            bekliyor = (st.get("privacyStatus") == "private" and bool(pub) and
                        datetime.fromisoformat(pub.replace("Z", "+00:00")) > simdi)
            sonuc[v["id"]] = {
                "engel": onemli_engel(rr),
                "tum_engel": sorted((rr or {}).get("blocked") or []),
                "gizli_ve_bekliyor": bekliyor,
            }
    return sonuc


def sil(video_id):
    """Gizli + yayini gelecekte olan videoyu siler. Basarili olursa True.
    Video yayindaysa ya da durumu okunamazsa SILMEZ (False)."""
    try:
        d = durumlar([video_id]).get(video_id)
        if not d or not d["gizli_ve_bekliyor"]:
            print(f"  SILINMEDI ({video_id}): video gizli/bekleyen degil — "
                  "yayindaki videoya dokunulmaz")
            return False
        _youtube().videos().delete(id=video_id).execute()
        print(f"  telifli gizli video silindi: {video_id}")
        return True
    except Exception as e:
        print(f"  silinemedi ({video_id}): {e}")
        return False
