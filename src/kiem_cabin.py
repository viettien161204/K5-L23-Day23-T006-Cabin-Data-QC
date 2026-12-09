"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict
import numpy as np
from PIL import Image, ImageDraw

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Bắt dạng Ho_Ten và GPS kèm toạ độ."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|(?:GPS|gps)[^0-9\n]{0,10}-?\d+\.\d+")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Kiểm tra phiếu đồng ý cho dữ liệu thật."""
    muc_tick = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        cid = r["consent_id"].strip()
        if not cid:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "clip real thiếu consent_id")
            continue
        p = L["phieu"].get(cid)
        if not p:
            flag("hoso", r["file"], "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2", f"không thấy phiếu {cid}")
            continue
        if p["person_id"] != r["person_id"]:
            flag("hoso", r["file"], "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"phiếu {cid} của {p['person_id']} != {r['person_id']}")
        ly_do = []
        if p["trang_thai"] == "da_rut":
            ly_do.append("đã rút đồng ý")
        if p["nguoi_tick"] != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={p['nguoi_tick']}")
        thieu = [m for m in muc_tick if p.get(m) != "1"]
        if thieu:
            ly_do.append("thiếu tick: " + ",".join(thieu))
        if ly_do:
            flag("hoso", r["file"], "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"phiếu {cid}: " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3). Kiểm tra chia tập và ma trận phủ."""
    nguoi_tap = defaultdict(set)
    dem_o = Counter()
    for r in L["manifest"]:
        sp = L["chia_tap"].get(r["file"])
        if sp:
            if r["source"] != "real" and sp == "test":
                flag("hoso", r["file"], "split", "synth_trong_test", "cao", "Ô 3", "synthetic nằm trong tập test")
            if r["source"] == "real" and r["person_id"]:
                nguoi_tap[r["person_id"]].add(sp)
        if r["source"] == "real":
            ng = L["nguoi"].get(r["person_id"])
            if ng:
                dem_o[(ng["phu_kien"], r["light"])] += 1
    for pid, taps in sorted(nguoi_tap.items()):
        if "train" in taps and "test" in taps:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3", f"{pid} có mặt ở cả train và test")
    mt = L["muc_tieu"]
    muc_tieu = mt["muc_tieu_moi_o"]
    for h in mt["hang"]:
        for c in mt["cot"]:
            if dem_o[(h, c)] < muc_tieu:
                flag("hoso", "ma_tran", f"{h}|{c}", "o_thieu", "tb", "Ô 1",
                     f"ô {h}×{c}: {dem_o[(h, c)]}/{muc_tieu} clip thật")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame."""
    for clip, frs in L["frames"].items():
        by_f = {int(r["frame"]): r for r in frs}
        # Nhãn frame ngoài GIA_TRI
        loi_gt = []
        for r in frs:
            if any(r[col] not in vals for col, vals in GIA_TRI.items()):
                loi_gt.append(int(r["frame"]))
        for a, b in gop_frame(loi_gt):
            flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS", "nhãn frame ngoài tập GIA_TRI")
        # Sự kiện cùng loại chồng nhau
        theo_loai = defaultdict(list)
        for e in L["events"].get(clip, []):
            s, t = int(e["start"]), int(e["end"])
            if s <= t:
                theo_loai[e["event"]].append((s, t))
        for ten, ds in theo_loai.items():
            ds.sort()
            for i in range(1, len(ds)):
                if ds[i][0] <= ds[i - 1][1]:
                    flag("dms", clip, f"{ds[i][0]}-{min(ds[i][1], ds[i - 1][1])}",
                         "chong_lan", "cao", "DMS", f"hai sự kiện {ten} chồng lấn")
        # a) Sự kiện -> frame
        for e in L["events"].get(clip, []):
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s or t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                continue
            seg = [by_f[f] for f in range(s, t + 1) if f in by_f]
            if not seg:
                continue
            if ten == "eyes_closed" and any(r["eye"] == "open" for r in seg):
                flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS", "eyes_closed có frame eye=open")
            elif ten == "yawn" and sum(r["mouth"] == "yawn" for r in seg) < len(seg) / 2:
                flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS", "yawn có <50% frame mouth=yawn")
            elif ten == "phone" and sum(r["gaze"] == "phone" for r in seg) < len(seg) / 2:
                flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS", "phone có <50% frame gaze=phone")
        # b) Frame -> sự kiện
        for ten, col, val in (("eyes_closed", "eye", "closed"), ("yawn", "mouth", "yawn"), ("phone", "gaze", "phone")):
            min_len = SO_FRAME_TOI_THIEU[ten]
            for rs, re_idx in runs([r[col] == val for r in frs]):
                fs, fe = int(frs[rs]["frame"]), int(frs[re_idx]["frame"])
                do_dai = fe - fs + 1
                if do_dai < min_len:
                    continue
                co_phu = any(
                    max(0, min(fe, t) - max(fs, s) + 1) >= do_dai / 2
                    for s, t in theo_loai.get(ten, [])
                )
                if not co_phu:
                    flag("dms", clip, f"{fs}-{fe}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{col}={val} liên tục {do_dai} frame thiếu sự kiện {ten}")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye theo ngưỡng từng clip."""
    for clip, frs in L["frames"].items():
        for mat in ("mattrai", "matphai"):
            ear_mo, ear_theo_f = [], {}
            for r in frs:
                f = int(r["frame"])
                v = ear_mat(diem_dung_duoc(L, clip, f), mat)
                if v is not None:
                    ear_theo_f[f] = v
                    if r["eye"] == "open":
                        ear_mo.append(v)
            if not ear_mo:
                continue
            med = statistics.median(ear_mo)
            nguong = 0.45 * med
            lech = [int(r["frame"]) for r in frs
                    if r["eye"] == "open" and int(r["frame"]) in ear_theo_f and ear_theo_f[int(r["frame"])] < nguong]
            for a, b in gop_frame(lech):
                if b - a + 1 >= 5:
                    flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "tb", "DMS × Bài 3",
                         f"{mat}: eye=open nhưng EAR < 45% trung vị ({med:.3f})")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50)."""
    for clip, frs in L["frames"].items():
        f_trung, f_thieu, f_occ_out, f_dao = [], [], [], []
        for r in frs:
            f = int(r["frame"])
            pts = L["diem"].get((clip, f), [])
            if not pts:
                continue
            pids = [int(p["point_id"]) for p in pts]
            if len(pids) != len(set(pids)):
                f_trung.append(f)
            pid_set = set(pids)
            if any(not any(p in pid_set for p in sk_ids) for sk_ids in SKELETON.values()):
                f_thieu.append(f)
            if any(p["occluded"] == "1" and p["outside"] == "1" for p in pts):
                f_occ_out.append(f)
            d = diem_dung_duoc(L, clip, f)
            ml = [d[p][0] for p in SKELETON["mattrai"] if p in d]
            mr = [d[p][0] for p in SKELETON["matphai"] if p in d]
            ll = [d[p][0] for p in SKELETON["longmaytrai"] if p in d]
            lr = [d[p][0] for p in SKELETON["longmayphai"] if p in d]
            if (ml and mr and statistics.mean(ml) >= statistics.mean(mr)) or \
               (ll and lr and statistics.mean(ll) >= statistics.mean(lr)):
                f_dao.append(f)
        for ds, qt, ct in (
            (f_trung, "trung_point_id", "trùng point_id trong frame"),
            (f_thieu, "thieu_skeleton", "thiếu hẳn một skeleton"),
            (f_occ_out, "occ_va_out", "điểm vừa occluded=1 vừa outside=1"),
            (f_dao, "dao_trai_phai", "đảo trái/phải mắt hoặc lông mày theo ảnh"),
        ):
            for a, b in gop_frame(ds):
                flag("dms", clip, f"{a}-{b}", qt, "cao", "Bài 3", ct)

def _poly_mask(seg, w, h):
    im = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(im)
    if isinstance(seg, list):
        for poly in seg:
            if len(poly) >= 6:
                pts = [(poly[i], poly[i + 1]) for i in range(0, len(poly) - 1, 2)]
                draw.polygon(pts, fill=1)
    return np.array(im, dtype=bool)

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn)."""
    img_size = {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        w, h = img_size[img]
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        diag_by_seat = defaultdict(list)
        belt_masks = []
        for b in belts:
            m = _poly_mask(b.get("segmentation", []), w, h)
            belt_masks.append((b, m))
            at = b.get("attributes", {})
            if at.get("part") == "diagonal" and at.get("seat"):
                diag_by_seat[at["seat"]].append((b, m))
        for p in persons:
            at = p.get("attributes", {})
            seat = at.get("seat")
            if at.get("belt") == "fastened" and seat and not diag_by_seat[seat]:
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"{seat} belt=fastened nhưng thiếu mặt nạ diagonal")
            pose = L["pose"].get(p["id"], {})
            for wk in (10, 11):
                pt = pose.get(wk)
                if pt and pt["occluded"] == "0" and pt["outside"] == "0" and pt["x"] != "":
                    wx, wy = int(round(float(pt["x"]))), int(round(float(pt["y"])))
                    if 0 <= wx < w and 0 <= wy < h:
                        for b, m in diag_by_seat.get(seat, []):
                            if m[wy, wx]:
                                flag("oms", img, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                                     f"mặt nạ {b['id']} phủ cổ tay {wk} của person {p['id']}")
                                break
        for i in range(len(belt_masks)):
            b1, m1 = belt_masks[i]
            a1 = int(m1.sum())
            for j in range(i + 1, len(belt_masks)):
                b2, m2 = belt_masks[j]
                mn = min(a1, int(m2.sum()))
                if mn > 0:
                    inter = int((m1 & m2).sum())
                    if inter / mn > 0.30:
                        flag("oms", img, f"ann={b1['id']};{b2['id']}", "mat_na_trung", "cao", "Bài 2",
                             f"hai mặt nạ trùng {inter / mn:.0%} diện tích mặt nạ nhỏ hơn")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            pid = a["id"]
            pose = L["pose"].get(pid)
            if not pose:
                flag("oms", img, f"ann={pid}", "thieu_pose", "cao", "Bài 4", "person không có skeleton pose")
                continue
            if any(r["occluded"] == "1" and r["outside"] == "1" for r in pose.values()):
                flag("oms", img, f"ann={pid}", "pose_occ_out", "cao", "Bài 4", "pose có điểm vừa occluded vừa outside")
            vis = [pt for pt, r in pose.items() if r["occluded"] == "0" and r["outside"] == "0" and r["x"] != ""]
            co_dau = any(pt in pose and pose[pt]["outside"] == "0" and pose[pt]["x"] != "" for pt in MOC_DAU)
            scopes = {r.get("scope", "").strip() for r in pose.values() if r.get("scope", "").strip()}
            if len(vis) < NGUONG_POSE_VISIBLE and co_dau and "UNCERTAIN_SCOPE" not in scopes:
                flag("oms", img, f"ann={pid}", "pose_thieu_scope", "tb", "Bài 4",
                     f"chỉ {len(vis)} điểm Visible (<{NGUONG_POSE_VISIBLE}), thiếu UNCERTAIN_SCOPE")
            def ptx(k):
                r = pose.get(k)
                return float(r["x"]) if r and r["outside"] == "0" and r["x"] != "" else None
            x6, x7, x12, x13 = ptx(6), ptx(7), ptx(12), ptx(13)
            if (x6 is not None and x7 is not None and x7 >= x6) or \
               (x12 is not None and x13 is not None and x13 >= x12):
                flag("oms", img, f"ann={pid}", "pose_dao_lr", "cao", "Bài 4",
                     "đảo L/R ở vai (6/7) hoặc hông (12/13)")

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt tên viết thường, toạ độ không có chữ GPS, biển số."""
    bt_ten = re.compile(r"\b(?:nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly)[._][a-z]+[._][a-z]+\b", re.I)
    bt_ten_cb = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
    bt_gps = re.compile(r"-?\d{1,3}\.\d{3,}\s*[,;\s]\s*-?\d{1,3}\.\d{3,}")
    bt_bs = re.compile(r"\b\d{2}[A-Z]{1,2}-\d{3}\.?\d{2}\b")
    for r in L["manifest"]:
        txt = r["file"] + " " + r["ghi_chu"]
        if bt_ten.search(txt) and not bt_ten_cb.search(txt):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh_ten_nang_cao", "cao", "Ô 2+", "tên thật viết thường")
        if bt_gps.search(txt) and not re.search(r"GPS|gps", txt):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh_gps_nang_cao", "cao", "Ô 2+", "toạ độ không có chữ GPS")
        if bt_bs.search(txt):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh_bien_so", "cao", "Ô 2+", "biển số xe trong tên/ghi chú")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR cao >= 10 frame mà mouth != yawn; lệch số sự kiện so với kịch bản."""
    for clip, frs in L["frames"].items():
        mar_dong, mar_f = [], {}
        for r in frs:
            f = int(r["frame"])
            v = mar(diem_dung_duoc(L, clip, f))
            if v is not None:
                mar_f[f] = v
                if r["mouth"] == "closed":
                    mar_dong.append(v)
        if mar_dong:
            nguong = max(0.65, statistics.median(mar_dong) * 2.5)
            cao = [int(r["frame"]) for r in frs
                   if r["mouth"] not in ("yawn", "occluded") and int(r["frame"]) in mar_f and mar_f[int(r["frame"])] > nguong]
            for a, b in gop_frame(cao):
                if b - a + 1 >= 10:
                    flag("dms", clip, f"{a}-{b}", "mar_vs_nhan", "thap", "DMS+", f"MAR > {nguong:.2f} nhưng mouth != yawn")
    # Lệch kịch bản
    clip_sc = {os.path.splitext(r["file"])[0]: r["scenario"] for r in L["manifest"]}
    for clip in L["frames"]:
        sc = clip_sc.get(clip)
        if not sc or sc not in L["kich_ban"]:
            continue
        kv = L["kich_ban"][sc]["su_kien_ky_vong"].strip()
        if not kv or kv == "-":
            continue
        dem = Counter(e["event"] for e in L["events"].get(clip, []) if int(e["start"]) <= int(e["end"]))
        lech = []
        for muc in kv.split(";"):
            ten, so = muc.split("=")
            if dem[ten.strip()] != int(so):
                lech.append(f"{ten.strip()}: có {dem[ten.strip()]} != {so}")
        if lech:
            flag("dms", clip, "", "lech_kich_ban", "thap", "DMS+", "; ".join(lech))

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông; belt=fastened mà hai vai không Visible; child_seat lệch hoặc không có trẻ."""
    ten = L["ten_lop"]
    vung = L["vung_ghe"]
    for img, anns in L["anh"].items():
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        cseats = [a for a in anns if ten[a["category_id"]] == "child_seat"]
        for p in persons:
            pid = p["id"]
            at = p.get("attributes", {})
            pose = L["pose"].get(pid, {})
            # seat theo hông (12, 13)
            if 12 in pose and 13 in pose and pose[12]["x"] != "" and pose[13]["x"] != "" and \
               pose[12]["outside"] == "0" and pose[13]["outside"] == "0":
                hx = (float(pose[12]["x"]) + float(pose[13]["x"])) / 2
                hy = (float(pose[12]["y"]) + float(pose[13]["y"])) / 2
                ghe_hong = next((g for g, (x1, y1, x2, y2) in vung.items() if x1 <= hx <= x2 and y1 <= hy <= y2), None)
                if ghe_hong and at.get("seat") and ghe_hong != at["seat"]:
                    flag("oms", img, f"ann={pid}", "seat_theo_hong", "tb", "Bài 1×4+",
                         f"hông ở {ghe_hong} nhưng seat={at['seat']}")
            # belt=fastened mà hai vai (6, 7) không Visible
            if at.get("belt") == "fastened" and pose:
                v6 = 6 in pose and pose[6]["occluded"] == "0" and pose[6]["outside"] == "0" and pose[6]["x"] != ""
                v7 = 7 in pose and pose[7]["occluded"] == "0" and pose[7]["outside"] == "0" and pose[7]["x"] != ""
                if not v6 and not v7:
                    flag("oms", img, f"ann={pid}", "belt_khong_can_cu", "tb", "Bài 1+",
                         "belt=fastened nhưng hai vai không Visible")
        for cs in cseats:
            cx, cy, cw, ch = cs["bbox"]
            cs_seat = cs.get("attributes", {}).get("seat")
            co_tre = False
            for p in persons:
                px, py, pw, ph = p["bbox"]
                pcx, pcy = px + pw / 2, py + ph / 2
                p_at = p.get("attributes", {})
                if p_at.get("age") == "child" and p_at.get("seat") == cs_seat:
                    co_tre = True
                if cx <= pcx <= cx + cw and cy <= pcy <= cy + ch and p_at.get("seat") != cs_seat:
                    flag("oms", img, f"ann={p['id']};{cs['id']}", "ghe_tre_lech", "tb", "Bài 1+",
                         f"person nằm trong child_seat ({cs_seat}) nhưng seat={p_at.get('seat')}")
            if not co_tre:
                flag("oms", img, f"ann={cs['id']}", "ghe_tre_khong_tre", "thap", "Bài 1+",
                     f"child_seat ở {cs_seat} không có nhãn person child (ghế trống hay thiếu nhãn?)")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt; thứ tự dọc mắt < mũi < miệng."""
    for clip, frs in L["frames"].items():
        f_ngoai, f_nhay, f_doc = [], [], []
        prev_sk = {}
        for r in frs:
            f = int(r["frame"])
            x1, y1, x2, y2 = float(r["face_x1"]), float(r["face_y1"]), float(r["face_x2"]), float(r["face_y2"])
            fw = max(1.0, x2 - x1)
            d = diem_dung_duoc(L, clip, f)
            if any(x < x1 - 5 or x > x2 + 5 or y < y1 - 5 or y > y2 + 5 for x, y in d.values()):
                f_ngoai.append(f)
            cur_sk = {}
            nhay = False
            for sk, ids in SKELETON.items():
                pts = [d[p] for p in ids if p in d]
                if pts:
                    cx = statistics.mean(p[0] for p in pts)
                    cy = statistics.mean(p[1] for p in pts)
                    cur_sk[sk] = (cx, cy)
                    if sk in prev_sk and math.hypot(cx - prev_sk[sk][0], cy - prev_sk[sk][1]) > 0.10 * fw:
                        nhay = True
            if nhay:
                f_nhay.append(f)
            prev_sk = cur_sk
            ymat = [d[p][1] for p in SKELETON["mattrai"] + SKELETON["matphai"] if p in d]
            ymui = [d[p][1] for p in SKELETON["songmui"] if p in d]
            ymieng = [d[p][1] for p in SKELETON["moingoai"] if p in d]
            if ymat and ymui and ymieng:
                if not (statistics.mean(ymat) < statistics.mean(ymui) < statistics.mean(ymieng)):
                    f_doc.append(f)
        for ds, qt, muc, ct in (
            (f_ngoai, "diem_ngoai_hop", "tb", "điểm Bài 3 nằm ngoài hộp mặt"),
            (f_nhay, "nhay_diem", "tb", "skeleton nhảy > 10% bề rộng mặt giữa 2 frame"),
            (f_doc, "thu_tu_doc", "thap", "thứ tự dọc mắt < mũi < miệng không đúng"),
        ):
            for a, b in gop_frame(ds):
                flag("dms", clip, f"{a}-{b}", qt, muc, "Bài 3+", ct)

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
