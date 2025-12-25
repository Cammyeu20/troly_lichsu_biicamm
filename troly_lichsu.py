import streamlit as st
import requests
from gtts import gTTS
from io import BytesIO
import base64
import streamlit.components.v1 as components
from openai import OpenAI

st.set_page_config(page_title="Trợ lý Lịch sử 4.0", layout="centered")

# ====== DÙNG API KEY TỪ STREAMLIT SECRETS ======
client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

def tra_loi_AI_lich_su(cau_hoi: str):
    prompt = (
        "Bạn là trợ lý chuyên về lịch sử. "
        "Hãy trả lời ngắn gọn, chính xác và không nói lan man.\n"
        f"Câu hỏi: {cau_hoi}\nTrả lời:"
    )
    try:
        completion = client.responses.create(
            model="gpt-4o-mini",
            input=prompt
        )
        return completion.output_text
    except Exception as e:
        return f"AI gặp lỗi: {e}"

# ======================
# 🖼️ LẤY ẢNH – LUÔN CÓ ẢNH (3 TẦNG)
# ======================
def lay_anh_minh_hoa(tu_khoa):
    placeholder = "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5c/Ancient_History_Collage.jpg/640px-Ancient_History_Collage.jpg"

    try:
        # 1️⃣ Wikipedia tiếng Việt
        url_vi = "https://vi.wikipedia.org/api/rest_v1/page/summary/" + tu_khoa.replace(" ", "_")
        r_vi = requests.get(url_vi, timeout=5)
        if r_vi.status_code == 200:
            data_vi = r_vi.json()
            if "thumbnail" in data_vi:
                return data_vi["thumbnail"]["source"]

        # 2️⃣ Wikipedia tiếng Anh
        url_en = "https://en.wikipedia.org/api/rest_v1/page/summary/" + tu_khoa.replace(" ", "_")
        r_en = requests.get(url_en, timeout=5)
        if r_en.status_code == 200:
            data_en = r_en.json()
            if "thumbnail" in data_en:
                return data_en["thumbnail"]["source"]

    except:
        pass

    # 3️⃣ Ảnh mặc định (KHÔNG BAO GIỜ LỖI)
    return placeholder

# ======================
# 🔍 TỪ KHÓA LỊCH SỬ
# ======================
history_keywords = [
    "lịch sử", "chiến tranh", "khởi nghĩa", "cách mạng",
    "triều đại", "vua", "thế chiến", "cổ đại", "trung đại",
    "hiện đại", "di tích", "danh lam", "quân", "trận",
    "đế quốc", "là ai", "bác hồ", "hồ chí minh", "nạn đói", "thế giới", 
    "kể tên", "thông tin", "phát xít", "dân chủ", "hậu quả ", "mỹ la-tinh", 
    "kinh tế", "hiệp hội", "giặc đói", "chiến dịch", "phong trào", "thắng lợi", "trật tự","xã hội",
    "thành tựu", "xu thế"

]

def is_history_question(question):
    q = question.lower()
    for kw in history_keywords:
        if kw in q:
            return True
    return False

# ======================
# ⚙️ CẤU HÌNH TRANG
# ======================

if "audio_unlocked" not in st.session_state:
    st.session_state["audio_unlocked"] = False

st.title("📚 TRỢ LÝ LỊCH SỬ 4.0")
st.write("👉 Bấm BẬT ÂM THANH (chỉ 1 lần), sau đó nhập câu hỏi rồi bấm Trả lời.")
st.write("📱 Trên IOS phải bấm ▶ để nghe.")
st.write("📱 Android/PC tự phát âm thanh.")

# ======================
# 👋 LỜI CHÀO KHI MỞ TRANG
# ======================
if "welcome_spoken" not in st.session_state:
    st.session_state["welcome_spoken"] = False

if not st.session_state["welcome_spoken"]:
    welcome_text = "Chào mừng bạn đã đến với trang trợ lý lịch sử nhé"

    try:
        mp3_fp = BytesIO()
        gTTS(text=welcome_text, lang="vi").write_to_fp(mp3_fp)
        mp3_fp.seek(0)
        welcome_b64 = base64.b64encode(mp3_fp.read()).decode()
    except:
        welcome_b64 = None

    if welcome_b64:
        audio_html = f"""
        <div id="welcome"></div>
        <script>
          (function(){{
            const isIOS = /iPhone|iPad|iPod/.test(navigator.userAgent);
            const audio = document.createElement('audio');
            audio.src = "data:audio/mp3;base64,{welcome_b64}";
            audio.playsInline = true;
            audio.controls = isIOS;
            document.getElementById("welcome").appendChild(audio);

            if (!isIOS) {{
                audio.autoplay = true;
                audio.play().catch(()=>{{}});
            }}
          }})();
        </script>
        """
        components.html(audio_html, height=80)

    st.session_state["welcome_spoken"] = True


st.markdown("""
<style>
/* NỀN TOÀN TRANG */
.stApp {
    background-color: #f5f1e6;
    color: #2b2b2b;
    font-family: "Segoe UI", serif;
}

/* TIÊU ĐỀ */
h1, h2, h3 {
    color: #5c3a21;
    text-align: center;
}

/* Ô NHẬP CÂU HỎI */
input[type="text"] {
    background-color: #fffaf0;
    border: 2px solid #c8b99c;
    border-radius: 10px;
    padding: 10px;
    font-size: 16px;
}

/* NÚT BẤM */
.stButton > button {
    background-color: #7b4f2c;
    color: #ffffff;
    border-radius: 12px;
    padding: 10px 22px;
    font-size: 16px;
    font-weight: 600;
    border: none;
    transition: all 0.3s ease;
}

/* HIỆU ỨNG HOVER */
.stButton > button:hover {
    background-color: #5c3a21;
    transform: scale(1.05);
}

/* HỘP TRẢ LỜI */
.stAlert {
    background-color: #e8dfc8;
    border-left: 6px solid #7b4f2c;
    border-radius: 10px;
}

/* AUDIO */
audio {
    margin-top: 10px;
    width: 100%;
}
</style>
""", unsafe_allow_html=True)

# ======================
# 🔓 NÚT BẬT ÂM THANH
# ======================
if st.button("🔊 BẬT ÂM THANH (1 lần)"):
    js = """
    <script>
        try {
            const ctx = new (window.AudioContext || window.webkitAudioContext)();
            if (ctx.state === 'suspended') ctx.resume();
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            gain.gain.value = 0;
            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start();
            osc.stop(ctx.currentTime + 0.05);
        } catch(e) {}
    </script>
    """
    components.html(js, height=0)
    st.session_state["audio_unlocked"] = True
    st.success("Âm thanh đã mở khoá!")


# ======================
# 📜 DỮ LIỆU LỊCH SỬ CƠ BẢN
# ======================
lich_su_data = {
    "trưng trắc": "Hai Bà Trưng khởi nghĩa chống quân Hán năm 40 sau Công Nguyên.",
    "ngô quyền": "Ngô Quyền đánh bại quân Nam Hán trên sông Bạch Đằng năm 938.",
    "lý thái tổ": "Năm 1010, Lý Thái Tổ dời đô về Thăng Long.",
    "trần hưng đạo": "Trần Hưng Đạo ba lần đánh bại quân Nguyên – Mông.",
    "lê lợi": "Lê Lợi lãnh đạo khởi nghĩa Lam Sơn và giành độc lập năm 1428."
}

def tra_loi_lich_su(cau_hoi: str):
    if not cau_hoi:
        return "Vui lòng nhập câu hỏi."
    cau_hoi = cau_hoi.lower()
    for key, value in lich_su_data.items():
        if key in cau_hoi:
            return value
    return None  # Không trả lời → dùng AI


# ======================
# 💬 GIAO DIỆN
# ======================
cau_hoi = st.text_input("❓ Nhập câu hỏi lịch sử:")

if st.button("📖 Trả lời"):

    # 🔒 CHẶN CÂU HỎI KHÔNG PHẢI LỊCH SỬ
    if not is_history_question(cau_hoi):
        st.error("❗ Tôi chỉ trả lời câu hỏi về lịch sử. Hãy thử hỏi lại nhé!")
        st.stop()

    # Ưu tiên dữ liệu có sẵn
    tra_loi = tra_loi_lich_su(cau_hoi)

    if tra_loi is None:
        tra_loi = tra_loi_AI_lich_su(cau_hoi)

    st.success(tra_loi)

    # Ảnh minh hoạ
    anh = lay_anh_minh_hoa(cau_hoi)
    st.image(anh, caption="Hình ảnh minh hoạ lịch sử", use_column_width=True)


    # TTS
    try:
        mp3_fp = BytesIO()
        gTTS(text=tra_loi, lang="vi").write_to_fp(mp3_fp)
        mp3_fp.seek(0)
        audio_b64 = base64.b64encode(mp3_fp.read()).decode()
    except:
        st.error("Lỗi tạo giọng nói.")
        audio_b64 = None

    if audio_b64:
        unlocked = "true" if st.session_state["audio_unlocked"] else "false"

        audio_html = f"""
        <div id="tts"></div>
        <script>
          (function(){{
            const isIOS = /iPhone|iPad|iPod/.test(navigator.userAgent);
            const unlocked = {unlocked};
            const audio = document.createElement('audio');
            audio.src = "data:audio/mp3;base64,{audio_b64}";
            audio.controls = true;
            audio.playsInline = true;
            document.getElementById("tts").appendChild(audio);

            if (!isIOS && unlocked) {{
                audio.autoplay = true;
                audio.play().catch(()=>{{}});
            }}
        }})();
        </script>
        """
        components.html(audio_html, height=120)
