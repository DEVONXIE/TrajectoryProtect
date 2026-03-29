import streamlit as st
import sys
import os
import folium
from streamlit_folium import st_folium
import pandas as pd
import json
import time

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from JsonVersion import TimeCluster, DataLoadAndSave

data = None
# -----------------------------
# 页面标题
# -----------------------------
st.title("时间泛化可视化")


# -----------------------------
# 加载轨迹数据
# -----------------------------
if "tracksPath" not in st.session_state or not st.session_state.tracksPath:
    st.warning("请先上传轨迹文件！")
    st.stop()

input_path = st.session_state.tracksPath
raw_data = DataLoadAndSave.loadData(input_path)

st.write(f"已加载 {len(raw_data)} 个轨迹点")

clusterNum = st.number_input("请输入k值", value=100)
# -----------------------------
# 时间泛化处理
# -----------------------------
if st.button("开始时间泛化"):

    data = TimeCluster.timeCluster(
        raw_data, clusterNum
    )  # 假设函数名是 timeGeneralization
    parent_path = os.path.dirname(input_path)
    output_path = os.path.join(parent_path, "TimeCluster.json")
    DataLoadAndSave.saveData(data, output_path)
    st.session_state.timeClusterPath = output_path
    tmp = st.success("时间泛化完成！")
    time.sleep(0.5)
    tmp.empty()

# -----------------------------
# 可视化部分
# -----------------------------
if "timeClusterPath" in st.session_state:
    data = DataLoadAndSave.loadData(st.session_state.timeClusterPath)
    df = pd.DataFrame(data)

    # 轨迹ID选择
    track_ids = df["trackId"].unique().tolist()
    selected_tracks = st.multiselect("选择要显示的轨迹ID", track_ids, default=track_ids)

    # 根据轨迹ID筛选
    df = df[df["trackId"].isin(selected_tracks)]

    # timeClusterLabel选择
    min_time = int(df["timeClusterLabel"].min())
    max_time = int(df["timeClusterLabel"].max())
    selected_time = st.slider(
        "选择 relativeTime", min_value=min_time, max_value=max_time, value=min_time
    )

    # 筛选时间点
    df_time = df[df["timeClusterLabel"] <= selected_time]

    if df_time.empty:
        st.warning("没有符合条件的轨迹点")
    else:
        # 地图中心计算
        center_lat = df_time["lat"].astype(float).mean()
        center_lon = df_time["lon"].astype(float).mean()

        m = folium.Map(
            location=[center_lat, center_lon], zoom_start=12, tiles="CartoDB positron"
        )

        track_color = st.session_state.track_colors

        # 添加轨迹点
        for _, row in df_time.iterrows():
            folium.CircleMarker(
                location=[float(row["lat"]), float(row["lon"])],
                radius=15,
                color=track_color[row["trackId"]],
                fill=True,
                fill_color=track_color[row["trackId"]],
                popup=f"trackId: {row['trackId']}\ntime: {row['time']}\nrelTime: {row['relativeTime']:.1f}",
            ).add_to(m)

        # 渲染地图
        st_folium(m, width=700, height=500)
    if st.button("进行时间泛化"):
        st.switch_page("pages/SpaceCluster.py")
