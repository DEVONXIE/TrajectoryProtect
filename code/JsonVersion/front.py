import streamlit as st
import folium
from streamlit_folium import st_folium
import json

st.title("轨迹可视化（点击查看 TrackId）")

# 读取 JSON 文件
with open("output\json\Trajectorys.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# 提取所有 trackId
track_ids = [track["trackId"] for track in data]

# Streamlit 多选框，默认全选
selected_ids = st.multiselect("选择要显示的轨迹", options=track_ids, default=1)

# 默认地图中心点
if data and data[0]["trajectory"]:
    start_lat, start_lon = data[0]["trajectory"][0]
else:
    start_lat, start_lon = 0, 0

# 创建 Folium 地图
m = folium.Map(location=[start_lat, start_lon], zoom_start=12)

# 不同轨迹用不同颜色
colors = ["red", "blue", "green", "purple", "orange", "darkred", "lightblue", "black"]

for i, track in enumerate(data):
    if track["trackId"] not in selected_ids:
        continue  # 跳过未选择的轨迹

    trajectory = track["trajectory"]
    color = colors[i % len(colors)]

    # 添加轨迹线，并绑定点击弹窗显示 TrackId
    folium.PolyLine(
        locations=trajectory,
        color=color,
        weight=4,
        opacity=0.8,
        popup=folium.Popup(f"Track ID: {track['trackId']}", max_width=300),
    ).add_to(m)

# 在 Streamlit 中显示
st_data = st_folium(m, width=800, height=600)
