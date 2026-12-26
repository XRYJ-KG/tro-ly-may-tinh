import tempfile
import unittest
from pathlib import Path

import tro_ly as t


class Lenh(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.g = Path(self.d.name).resolve()
        for n in ("a.jpg", "b.pdf", "Ảnh đẹp.png"):
            (self.g / n).write_text(n, "utf-8")

    def tearDown(self):
        self.d.cleanup()

    def chay(self, lenh):
        t.lam(t.hoan_chinh(t.ke_hoach(lenh, self.g), self.g), self.g, lenh)

    def ten(self):
        return sorted(p.name for p in t.tep_trong(self.g))

    def test_lam_roi_hoan_tac(self):
        truoc = self.ten()
        for lenh in ("phân loại thư mục", "xóa ảnh", "bỏ dấu tên file", "chuyển ảnh vào Kỷ niệm"):
            self.chay(lenh)
            self.assertNotEqual(self.ten(), truoc, lenh)
            t.hoan_tac(self.g)
            self.assertEqual(self.ten(), truoc, lenh)

    def test_khong_ghi_de(self):
        (self.g / "anh").mkdir()
        (self.g / "anh" / "a.jpg").write_text("cũ", "utf-8")
        self.chay("phân loại thư mục")
        self.assertEqual((self.g / "anh" / "a.jpg").read_text("utf-8"), "cũ")
        self.assertTrue((self.g / "anh" / "a (2).jpg").exists())

    def test_khong_ra_ngoai_va_khong_hieu(self):
        self.assertIsNone(t.ke_hoach("chuyển ảnh vào ..", self.g))
        self.assertIsNone(t.ke_hoach("chuyển ảnh vào ../x", self.g))
        self.assertIsNone(t.ke_hoach("format ổ cứng", self.g))


if __name__ == "__main__":
    unittest.main()
