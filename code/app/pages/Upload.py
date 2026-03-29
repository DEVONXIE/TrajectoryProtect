import sys
import streamlit as st
import os
import time
import json
import folium
from streamlit_folium import st_folium
from random import randint

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from JsonVersion import DataHandle, DataLoadAndSave

# 页面标题
st.set_page_config(page_title="基于差分隐私的轨迹保护", page_icon="🗺️")
st.title("基于差分隐私的轨迹保护")
# 初始化 session_state
if "tracksPath" not in st.session_state:
    st.session_state.tracksPath = None


# 文件上传（允许上传多个文件）
uploaded_files = st.file_uploader(
    "上传 GPX 文件（可多选）", type=["gpx"], accept_multiple_files=True
)

# 保存上传文件的文件夹
UPLOAD_BASE_DIR = r"D:\Code\毕设\project\resources\uploads"
os.makedirs(UPLOAD_BASE_DIR, exist_ok=True)

# 处理后的轨迹 JSON 文件夹
PROCESSED_BASE_DIR = r"D:\Code\毕设\project\output"


if not st.session_state.tracksPath and uploaded_files:
    # 用时间戳生成唯一文件夹保存
    timestamp = int(time.time())
    upload_dir = os.path.join(UPLOAD_BASE_DIR, str(timestamp))
    os.makedirs(upload_dir, exist_ok=True)
    for uploaded_file in uploaded_files:
        save_path = os.path.join(upload_dir, uploaded_file.name)

        # 保存文件
        with open(save_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        placeholder = st.empty()  # 占位符
        placeholder.success(f"文件已保存: {save_path}")
        time.sleep(0.5)
        placeholder.empty()  # 清空消息
    # 处理文件
    try:
        processed_dir = os.path.join(PROCESSED_BASE_DIR, str(timestamp))
        os.makedirs(processed_dir, exist_ok=True)
        processed_file_path = os.path.join(processed_dir, "tracks.json")
        # 读取和处理
        processed_data = DataHandle.dataHandle(upload_dir)
        DataLoadAndSave.saveData(processed_data, processed_file_path)
        st.success(f"{uploaded_file.name} 处理完成！")
        st.session_state.tracksPath = processed_file_path
    except Exception as e:
        st.error(f"{uploaded_file.name} 处理出错: {e}")


# 渲染轨迹
if st.session_state.tracksPath:
    combined_tracks = []
    with open(st.session_state.tracksPath, "r", encoding="utf-8") as f:
        tracks_data = json.load(f)
        combined_tracks.extend(tracks_data)
    # 获取轨迹ID
    track_ids = sorted(list({t["trackId"] for t in combined_tracks}))
    if "track_colors" not in st.session_state:
        st.session_state.track_colors = {
            tid: f"#{randint(0, 0xFFFFFF):06x}" for tid in track_ids
        }
    track_colors = st.session_state.track_colors

    # 侧边栏选择轨迹
    selected_tracks = st.multiselect("轨迹ID", options=track_ids, default=track_ids)

    if selected_tracks:
        # 地图中心
        lats = [
            float(p["lat"]) for p in combined_tracks if p["trackId"] in selected_tracks
        ]
        lons = [
            float(p["lon"]) for p in combined_tracks if p["trackId"] in selected_tracks
        ]
        center_lat = sum(lats) / len(lats)
        center_lon = sum(lons) / len(lons)

        m = folium.Map(
            location=[center_lat, center_lon], zoom_start=13, tiles="CartoDB positron"
        )

        # 绘制轨迹
        for tid in selected_tracks:
            track_points = [
                (float(p["lat"]), float(p["lon"]))
                for p in combined_tracks
                if p["trackId"] == tid
            ]
            folium.PolyLine(
                track_points,
                color=track_colors[tid],
                weight=5,
                opacity=0.8,
                tooltip=f"轨迹ID: {tid}",
            ).add_to(m)

        st_folium(m, width=700, height=500)

    else:
        st.info("请在选择轨迹以显示。")
    col1, col2, col3 = st.columns([1, 0.5, 1])

    with col2:
        if st.button("进行时间泛化"):
            st.switch_page("pages/TimeCluster.py")
else:
    st.info("请先上传文件并处理。")
