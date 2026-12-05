import os
import tempfile
import streamlit as st
from pedalboard import Pedalboard, LowpassFilter, Distortion, PeakFilter
from pedalboard.io import AudioFile

st.set_page_config(
    page_title="TOEIC音声劣化シミュレーター | リスニング対策ツール",
    page_icon="🎧",
    layout="centered",
)

# 使い方
with st.expander("📖 使い方", expanded=True):
    st.markdown("""
    1. 音声ファイル（WAV/MP3）をアップロードします。
    2. サイドバーでフィルタや歪みの強さを調整できます。
    3. 「音声の劣化変換を実行」ボタンを押すと、プレビューとダウンロードボタンが表示されます。
    """)

# サイドバーでエフェクトのパラメータを調整
st.sidebar.header("⚙️ エフェクト設定")
cutoff_freq = st.sidebar.slider(
    "ローパスフィルター(こもり具合 / Hz)", 
    min_value=500, max_value=8000, value=3000, step=100, 
    key="cutoff_slider"
)
drive_db = st.sidebar.slider(
    "歪み具合 / dB", 
    min_value=0, max_value=40, value=15, step=1, 
    key="drive_slider"
)

# ファイルアップロード
uploaded_file = st.file_uploader("音声ファイル(WAV/MP3)をアップロード", type=["wav", "mp3"])

if uploaded_file is not None:
    st.success("ファイルがアップロードされました！")
    
    # 一時ディレクトリの作成
    with tempfile.TemporaryDirectory() as tmpdir:
        input_path = os.path.join(tmpdir, uploaded_file.name)
        with open(input_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        if st.button("🔄 音声の劣化変換を実行"):
            with st.spinner("処理中..."):
                board = Pedalboard([
                Distortion(drive_db=drive_db),
                LowpassFilter(cutoff_frequency_hz=cutoff_freq)
                ])
                
                output_path = os.path.join(tmpdir, "degraded_" + uploaded_file.name)
                
                # 音声の読み込みと書き出し処理
                with AudioFile(input_path) as f:
                    audio = f.read(int(f.frames))
                    samplerate = f.samplerate
                
                effected = board(audio, samplerate)
                
                with AudioFile(output_path, 'w', samplerate=samplerate, num_channels=effected.shape[0]) as f:
                    f.write(effected)
                
                st.success("変換が完了しました！")
                
                # プレビュー再生
                st.audio(output_path)
                
                # ダウンロードボタン
                with open(output_path, "rb") as file:
                    st.download_button(
                        label="📥 変換済み音声をダウンロード",
                        data=file,
                        file_name="degraded_" + uploaded_file.name,
                        mime="audio/mpeg"
                    )
