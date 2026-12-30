from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


OUT = Path(__file__).with_name("prompt-caching.pptx")
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

BG = "0A1020"
PANEL = "151F31"
PANEL2 = "1C2A3E"
WHITE = "F4F7FB"
MUTED = "AFBBCD"
CYAN = "53D6D1"
ORANGE = "FFAA72"
GREEN = "71D6A5"
RED = "FF6378"
YELLOW = "F3CE71"
FONT = "Aptos"


def color(hex_color):
    return RGBColor.from_string(hex_color)


def add_box(slide, x, y, w, h, fill, radius=True, line=None):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color(fill)
    shape.line.fill.background() if line is None else None
    if line:
        shape.line.color.rgb = color(line)
    if radius:
        shape.adjustments[0] = 0.10
    return shape


def add_text(slide, text, x, y, w, h, size=18, fill=WHITE, bold=False,
             align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE, margin=0.02,
             font=FONT, italic=False):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = align
        p.space_before = Pt(0)
        p.space_after = Pt(0)
        p.font.name = font
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.italic = italic
        p.font.color.rgb = color(fill)
    return box


def new_slide(section, title, n):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color(BG)
    add_text(slide, section.upper(), 0.65, 0.38, 5.5, 0.30, 10, CYAN, True)
    add_text(slide, title, 0.65, 0.78, 12.0, 0.62, 27, WHITE, True)
    add_box(slide, 0.65, 1.48, 0.56, 0.035, CYAN, False)
    add_text(slide, "PROMPT CACHING  ·  CODING AGENT", 0.65, 7.08, 8.0, 0.20, 8, MUTED)
    add_text(slide, f"{n:02d} / 08", 11.75, 7.05, 0.9, 0.24, 9, MUTED, align=PP_ALIGN.RIGHT)
    return slide


def pill(slide, label, x, y, w, fill, text_fill=WHITE):
    add_box(slide, x, y, w, 0.37, fill)
    add_text(slide, label, x + 0.08, y + 0.015, w - 0.16, 0.33, 10, text_fill, True,
             align=PP_ALIGN.CENTER)


# 1 — Opening question
s = prs.slides.add_slide(prs.slide_layouts[6])
s.background.fill.solid()
s.background.fill.fore_color.rgb = color(BG)
add_box(s, 9.40, 0, 3.93, 7.5, PANEL, False)
add_text(s, "CODING AGENT  /  PROMPT CACHING", 0.78, 0.65, 7.2, 0.32, 11, CYAN, True)
add_text(s, "Một dòng\ntimestamp\nlàm mất cache", 0.78, 1.45, 8.45, 2.45, 34, WHITE, True)
add_text(s, "Tối ưu chi phí cho coding agent", 0.82, 4.05, 7.5, 0.46, 18, MUTED)
add_box(s, 0.80, 5.12, 7.82, 1.16, PANEL2)
add_text(s, "Vị trí của một dòng chữ có thể làm\nchi phí tăng gấp đôi không?", 1.08, 5.25, 7.28, 0.88, 21, WHITE, True)
pill(s, "8 PHÚT  ·  8 SLIDE", 9.82, 6.34, 2.65, CYAN, BG)
add_text(s, "01 / 08", 11.75, 7.05, 0.9, 0.24, 9, MUTED, align=PP_ALIGN.RIGHT)

# 2 — Rising input tokens
s = new_slide("01 · vấn đề", "Agent gửi lại context qua từng lượt", 2)
add_text(s, "Không có cache, input tăng khi agent tích lũy trạng thái.", 0.70, 1.72, 10.7, 0.38, 15, MUTED)
vals = [1765, 3312, 3897, 4078]
labels = ["Lượt 1", "Lượt 2", "Lượt 3", "Lượt 4"]
maxv = max(vals)
base_y = 5.90
chart_x = 1.28
bar_w = 1.48
gap = 1.18
for i, (v, lab) in enumerate(zip(vals, labels)):
    bh = 3.15 * v / maxv
    x = chart_x + i * (bar_w + gap)
    add_box(s, x, base_y - bh, bar_w, bh, ORANGE)
    add_text(s, f"{v:,}".replace(",", "."), x - 0.14, base_y - bh - 0.46, bar_w + 0.28, 0.35, 17, WHITE, True,
             align=PP_ALIGN.CENTER)
    add_text(s, lab, x - 0.10, base_y + 0.12, bar_w + 0.20, 0.34, 12, MUTED, align=PP_ALIGN.CENTER)
add_text(s, "TOKEN INPUT", 0.74, 2.42, 1.5, 0.25, 9, MUTED, True)
add_box(s, 9.94, 2.12, 2.55, 3.65, PANEL)
add_text(s, "API không\ntự nhớ lượt\ntrước.", 10.22, 2.48, 2.0, 1.20, 21, WHITE, True)
add_text(s, "Agent gửi lại\nhướng dẫn, file\nvà kết quả tool.", 10.22, 4.08, 2.05, 1.05, 14, MUTED)

# 3 — Prefix caching explanation
s = new_slide("02 · cơ chế", "Cache so khớp prefix từ đầu", 3)
add_text(s, "Thứ tự request", 0.75, 1.78, 2.2, 0.32, 12, MUTED, True)
blocks = [("tools", 0.80, 2.36, 2.40, CYAN), ("system", 3.28, 2.36, 2.40, PANEL2), ("messages", 5.76, 2.36, 3.05, PANEL2)]
for label, x, y, w, fill in blocks:
    add_box(s, x, y, w, 0.78, fill)
    add_text(s, label, x + 0.12, y + 0.06, w - 0.24, 0.64, 17, BG if fill == CYAN else WHITE, True, align=PP_ALIGN.CENTER)
for x in (3.12, 5.60):
    add_text(s, "→", x, 2.48, 0.24, 0.40, 16, MUTED, True, align=PP_ALIGN.CENTER)
add_box(s, 0.80, 3.48, 8.01, 0.60, "103046")
add_text(s, "PREFIX ĐƯỢC GIỮ ỔN ĐỊNH", 1.00, 3.58, 7.60, 0.34, 11, CYAN, True, align=PP_ALIGN.CENTER)
add_text(s, "Một thay đổi ở đầu làm phần sau không còn cache hit.", 0.84, 4.30, 7.8, 0.42, 14, MUTED)
add_box(s, 9.30, 1.90, 3.33, 1.66, PANEL)
add_text(s, "GHI CACHE", 9.58, 2.10, 2.8, 0.25, 10, ORANGE, True)
add_text(s, "1,25×", 9.58, 2.45, 1.55, 0.58, 27, WHITE, True)
add_text(s, "giá input", 11.02, 2.57, 1.26, 0.34, 10, MUTED)
add_box(s, 9.30, 3.82, 3.33, 1.66, PANEL)
add_text(s, "ĐỌC CACHE", 9.58, 4.02, 2.8, 0.25, 10, GREEN, True)
add_text(s, "0,1×", 9.58, 4.37, 1.55, 0.58, 27, WHITE, True)
add_text(s, "giá input", 11.02, 4.49, 1.26, 0.34, 10, MUTED)
add_text(s, "Đọc rẻ hơn, sau lần ghi đầu tiên.", 9.34, 5.78, 3.22, 0.42, 12, MUTED)

# 4 — Loop and experiment variants
s = new_slide("03 · thiết kế", "Giữ agent như nhau, đổi cách đặt timestamp", 4)
loop = [("model", 0.90), ("tool", 3.05), ("kết quả", 5.20), ("model", 7.35)]
for i, (label, x) in enumerate(loop):
    add_box(s, x, 1.90, 1.74, 0.68, PANEL2 if i != 0 else CYAN)
    add_text(s, label, x + 0.10, 1.98, 1.54, 0.50, 15, BG if i == 0 else WHITE, True, align=PP_ALIGN.CENTER)
    if i < len(loop) - 1:
        add_text(s, "→", x + 1.80, 2.04, 0.28, 0.40, 16, MUTED, True, align=PP_ALIGN.CENTER)
add_text(s, "CÙNG TASK · MODEL · TOOL · YÊU CẦU", 0.92, 2.82, 8.2, 0.27, 10, MUTED, True)
rows = [
    ("A", "Tắt cache", "Không ghi / đọc", MUTED),
    ("B", "Timestamp ở cuối", "Prefix ổn định", GREEN),
    ("C", "Timestamp ở đầu system", "Prefix đổi mỗi lượt", RED),
]
for i, (key, desc, result, accent) in enumerate(rows):
    y = 3.38 + i * 0.82
    add_box(s, 0.90, y, 8.22, 0.66, PANEL)
    pill(s, key, 1.08, y + 0.15, 0.46, accent, BG)
    add_text(s, desc, 1.82, y + 0.08, 3.72, 0.48, 14, WHITE, True)
    add_text(s, result, 5.72, y + 0.08, 3.10, 0.48, 12, accent, True, align=PP_ALIGN.RIGHT)
add_box(s, 9.55, 3.38, 2.80, 2.30, "103046")
add_text(s, "CÂU HỎI", 9.82, 3.72, 2.10, 0.25, 10, CYAN, True)
add_text(s, "Dòng thay đổi\nnằm ở đâu\ntrong prefix?", 9.82, 4.12, 2.18, 1.10, 19, WHITE, True)

# 5 — Demo agenda
s = new_slide("04 · demo", "Quan sát cache trong dashboard", 5)
add_text(s, "2:30  ·  chuyển sang dashboard", 0.74, 1.72, 7.0, 0.36, 15, CYAN, True)
steps = [
    ("01", "Replay A", "input tăng qua 4 lượt", ORANGE),
    ("02", "So sánh A / B", "chi phí cộng dồn", GREEN),
    ("03", "Replay C", "timestamp đỏ · hit 0%", RED),
    ("04", "Xóa timestamp", "chạy lại cấu hình C", CYAN),
    ("05", "Tổng hợp", "hit ~69% · test PASS", GREEN),
]
for i, (num, title, detail, accent) in enumerate(steps):
    x = 0.76 + i * 2.48
    add_box(s, x, 2.56, 2.18, 2.44, PANEL)
    add_text(s, num, x + 0.18, 2.78, 0.68, 0.34, 13, accent, True)
    add_box(s, x + 0.20, 3.30, 1.75, 0.035, accent, False)
    add_text(s, title, x + 0.18, 3.52, 1.82, 0.56, 15, WHITE, True)
    add_text(s, detail, x + 0.18, 4.18, 1.82, 0.58, 11, MUTED)
add_text(s, "Mã log: A 8ed93048  ·  B 4ad96246  ·  C 205e5a3c", 0.80, 5.55, 10.5, 0.33, 12, MUTED)
add_text(s, "Nếu API chậm: dùng log C đã sửa 7da93ec8.", 0.80, 6.02, 10.5, 0.32, 11, MUTED)

# 6 — Results table
s = new_slide("05 · kết quả", "Cache đúng cách giảm chi phí 43%", 6)
add_text(s, "Trung bình 3 lần chạy mỗi cấu hình", 0.75, 1.70, 8.0, 0.34, 13, MUTED)
cols = [0.88, 3.18, 6.28, 9.43]
widths = [2.15, 2.95, 2.95, 2.95]
headers = [("", WHITE), ("A · TẮT CACHE", MUTED), ("B · CACHE ĐÚNG", GREEN), ("C · TIMESTAMP ĐẦU", RED)]
for x, w, (txt, accent) in zip(cols, widths, headers):
    add_box(s, x, 2.18, w, 0.66, PANEL2 if txt else PANEL)
    if txt:
        add_text(s, txt, x + 0.10, 2.25, w - 0.20, 0.48, 11, accent, True, align=PP_ALIGN.CENTER)
rows = [
    ("Hit rate", "0%", "69%", "0%"),
    ("Tổng chi phí (USD)", "0,0354", "0,0201", "0,0408"),
    ("So với A", "–", "−43%", "+16%"),
    ("Test pass", "3/3", "3/3", "3/3"),
]
for i, row in enumerate(rows):
    y = 2.95 + i * 0.72
    for j, (x, w, val) in enumerate(zip(cols, widths, row)):
        fill = PANEL if i % 2 == 0 else "101A2A"
        add_box(s, x, y, w, 0.60, fill)
        c = WHITE if j == 0 else (GREEN if j == 2 else RED if j == 3 and i == 2 else WHITE)
        add_text(s, val, x + 0.12, y + 0.05, w - 0.24, 0.48, 14 if j == 0 else 16,
                 c, j == 2 or (j == 3 and i == 2), align=PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER)
add_box(s, 2.10, 6.05, 8.92, 0.58, "103046")
add_text(s, "C  ≈  2,03×  chi phí của B", 2.30, 6.12, 8.52, 0.42, 16, WHITE, True, align=PP_ALIGN.CENTER)

# 7 — Limitations
s = new_slide("06 · giới hạn", "Kết quả minh họa, chưa phải quy luật chung", 7)
cards = [
    ("MẪU NHỎ", "1 bug nhỏ\n1 model\n3 lần / cấu hình", ORANGE),
    ("ĐỘ TRỄ", "Các khoảng đo\nchồng lấn; chưa thấy\nkhác biệt rõ", CYAN),
    ("PHẠM VI", "Chưa khái quát\ncho task hoặc model\nkhác", GREEN),
]
for i, (heading, body, accent) in enumerate(cards):
    x = 0.84 + i * 4.10
    add_box(s, x, 2.20, 3.68, 2.85, PANEL)
    add_box(s, x + 0.26, 2.52, 0.48, 0.045, accent, False)
    add_text(s, heading, x + 0.26, 2.82, 3.12, 0.35, 11, accent, True)
    add_text(s, body, x + 0.26, 3.40, 3.12, 1.22, 18, WHITE, True)
add_text(s, "Chi phí khác biệt rõ trong mẫu này; độ trễ thì chưa.", 0.90, 5.65, 10.0, 0.38, 15, MUTED)

# 8 — Closing
s = prs.slides.add_slide(prs.slide_layouts[6])
s.background.fill.solid()
s.background.fill.fore_color.rgb = color(BG)
add_text(s, "07 · KẾT LUẬN", 0.78, 0.65, 4.8, 0.34, 11, CYAN, True)
add_text(s, "Nội dung ổn định\nđể trước, nội dung\nhay đổi để cuối.", 0.78, 1.52, 9.4, 2.60, 34, WHITE, True)
add_box(s, 0.82, 4.63, 8.66, 0.78, PANEL)
add_text(s, "Có: C tốn khoảng gấp đôi B trong thí nghiệm này.", 1.08, 4.76, 8.14, 0.50, 17, GREEN, True)
add_text(s, "Cảm ơn — mời đặt câu hỏi", 0.84, 5.86, 7.0, 0.48, 19, MUTED)
add_box(s, 10.08, 1.18, 2.35, 4.92, PANEL)
add_text(s, "PREFIX", 10.40, 1.65, 1.65, 0.28, 10, MUTED, True)
for i, (label, c) in enumerate([("stable", CYAN), ("stable", CYAN), ("stable", CYAN), ("variable", ORANGE)]):
    y = 2.20 + i * 0.78
    add_box(s, 10.39, y, 1.72, 0.50, c)
    add_text(s, label, 10.50, y + 0.04, 1.50, 0.40, 11, BG, True, align=PP_ALIGN.CENTER)
add_text(s, "08 / 08", 11.75, 7.05, 0.9, 0.24, 9, MUTED, align=PP_ALIGN.RIGHT)

prs.save(OUT)
print(OUT)
