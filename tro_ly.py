#!/usr/bin/env python3
"""Trợ lý tệp ra lệnh bằng tiếng Việt: xem trước, làm, và hoàn tác được.

Không bao giờ xóa hẳn: "xóa" là chuyển vào thư mục .thung-rac.
Mọi việc chỉ diễn ra bên trong thư mục được chỉ định.
"""
import argparse, json, re, shutil, sys, unicodedata
from datetime import datetime
from pathlib import Path

NHOM = {"anh": ".jpg .jpeg .png .gif .webp .heic", "video": ".mp4 .mov .mkv .avi .webm",
        "nhac": ".mp3 .wav .m4a .flac .ogg", "tai-lieu": ".pdf .doc .docx .xls .xlsx .ppt .pptx .txt .md .csv",
        "nen": ".zip .rar .7z .tar .gz", "cai-dat": ".exe .msi .apk .dmg"}
NHOM = {k: set(v.split()) for k, v in NHOM.items()}
LOAI = {"ảnh": "anh", "video": "video", "nhạc": "nhac", "tài liệu": "tai-lieu", "file nén": "nen", "bộ cài": "cai-dat"}
RAC, NHAT_KY = ".thung-rac", ".tro-ly-nhat-ky.json"


def tep_trong(goc):
    return sorted(p for p in goc.iterdir() if p.is_file() and not p.is_symlink() and not p.name.startswith("."))


def loai_cua(p):
    return next((k for k, v in NHOM.items() if p.suffix.lower() in v), "khac")


def khong_dau(s):
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in s if not unicodedata.combining(c))


def ke_hoach(lenh, goc):
    """Câu tiếng Việt -> danh sách (nguồn, đích). None nếu không hiểu."""
    c = " ".join(unicodedata.normalize("NFC", lenh).lower().split())
    loai = "|".join(LOAI)
    tep = tep_trong(goc)
    if re.fullmatch(r"(sắp xếp|phân loại|dọn)( lại)?( thư mục)?( theo loại)?", c):
        return [(p, goc / loai_cua(p) / p.name) for p in tep]
    if re.fullmatch(r"(sắp xếp|phân loại|gom)( lại)? (ảnh )?theo tháng", c):
        return [(p, goc / datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m") / p.name) for p in tep]
    m = re.fullmatch(rf"(?:chuyển|đưa|gom) (?:hết |tất cả )?({loai}) (?:vào|sang) (?:thư mục )?([^/\\]+)", c)
    if m:
        ten = m[2].strip().strip('"')
        if ten.startswith(".") or re.search(r'[<>:"|?*]', ten):
            return None
        return [(p, goc / ten / p.name) for p in tep if loai_cua(p) == LOAI[m[1]]]
    m = re.fullmatch(rf"xó?a (?:hết |tất cả )?(?:({loai})|file (?:đuôi )?(\.\w+))(?: cũ hơn (\d+) ngày)?", c)
    if m:
        moc = datetime.now().timestamp() - int(m[3]) * 86400 if m[3] else None
        return [(p, goc / RAC / p.name) for p in tep
                if (loai_cua(p) == LOAI[m[1]] if m[1] else p.suffix.lower() == m[2])
                and (moc is None or p.stat().st_mtime < moc)]
    if re.fullmatch(r"(bỏ dấu|đổi) tên( file| tệp)?( thành)?( không dấu)?", c):
        return [(p, goc / re.sub(r"\s+", "-", khong_dau(p.name))) for p in tep
                if re.sub(r"\s+", "-", khong_dau(p.name)) != p.name]
    return None


def khong_trung(p, da_dat):
    n, i = p, 2
    while n.exists() or n in da_dat:
        n = p.with_name(f"{p.stem} ({i}){p.suffix}")
        i += 1
    da_dat.add(n)
    return n


def hoan_chinh(viec, goc):
    """Tránh ghi đè và chặn mọi đích nằm ngoài thư mục làm việc."""
    da_dat, out = set(), []
    for src, dst in viec:
        if src == dst:
            continue
        if not dst.parent.resolve().is_relative_to(goc.resolve()):
            raise SystemExit(f"Từ chối: {dst} nằm ngoài thư mục làm việc")
        out.append((src, khong_trung(dst, da_dat)))
    return out


def doc_nhat_ky(goc):
    p = goc / NHAT_KY
    return json.loads(p.read_text("utf-8")) if p.exists() else []


def ghi_nhat_ky(goc, nk):
    (goc / NHAT_KY).write_text(json.dumps(nk, ensure_ascii=False, indent=1), "utf-8")


def lam(viec, goc, lenh):
    nk = doc_nhat_ky(goc)
    lan = {"lenh": lenh, "viec": []}
    nk.append(lan)
    for src, dst in viec:
        dst.parent.mkdir(parents=True, exist_ok=True)
        lan["viec"].append([src.relative_to(goc).as_posix(), dst.relative_to(goc).as_posix()])
        ghi_nhat_ky(goc, nk)  # ghi trước khi chuyển: mất điện giữa chừng vẫn hoàn tác được
        if dst.exists():
            raise SystemExit(f"Dừng: {dst} vừa xuất hiện, không ghi đè")
        shutil.move(src, dst)


def hoan_tac(goc):
    nk = doc_nhat_ky(goc)
    if not nk:
        return "Không có gì để hoàn tác."
    lan = nk[-1]
    ket, con = 0, []
    for src, dst in reversed(lan["viec"]):
        s, d = goc / src, goc / dst
        if not s.resolve().is_relative_to(goc.resolve()) or not d.resolve().is_relative_to(goc.resolve()):
            continue
        if d.exists() and not s.exists():
            s.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(d, s)
            ket += 1
        elif d.exists():
            con.append([src, dst])
    if con:
        lan["viec"] = con[::-1]
    else:
        nk.pop()
    ghi_nhat_ky(goc, nk)
    them = f", còn {len(con)} tệp chưa trả về được vì chỗ cũ đã có tệp khác" if con else ""
    return f"Đã hoàn tác {ket} tệp của lệnh “{lan['lenh']}”{them}."


def main(argv=None):
    ap = argparse.ArgumentParser(description="Trợ lý tệp tiếng Việt, có hoàn tác")
    ap.add_argument("lenh", help='vd: "phân loại thư mục", "xóa bộ cài cũ hơn 30 ngày", "hoàn tác"')
    ap.add_argument("--thu-muc", type=Path, required=True)
    ap.add_argument("--dong-y", action="store_true", help="không hỏi lại")
    a = ap.parse_args(argv)
    goc = a.thu_muc.resolve()
    if not goc.is_dir():
        raise SystemExit("Không có thư mục đó")
    if goc in (Path(goc.anchor), Path.home().resolve()):
        raise SystemExit("Từ chối chạy trên gốc ổ đĩa hoặc thư mục người dùng. Chọn thư mục con.")
    if a.lenh.strip().lower() in ("hoàn tác", "undo"):
        print(hoan_tac(goc))
        return 0
    viec = ke_hoach(a.lenh, goc)
    if viec is None:
        print("Chưa hiểu lệnh này. Xem danh sách lệnh trong README.")
        return 2
    viec = hoan_chinh(viec, goc)
    if not viec:
        print("Không có tệp nào khớp.")
        return 0
    for s, d in viec:
        print(f"{s.name}  ->  {d.relative_to(goc)}")
    if not a.dong_y and input(f"Làm {len(viec)} việc trên? (c/k) ").strip().lower() != "c":
        print("Đã hủy.")
        return 0
    lam(viec, goc, a.lenh)
    print('Xong. Muốn trả lại: chạy lệnh "hoàn tác".')
    return 0


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    sys.exit(main())
