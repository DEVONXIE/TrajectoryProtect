import os
import sys
import streamlit as st
import json
import folium
import time
from streamlit_folium import st_folium

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from JsonVersion.DataLoadAndSave import loadData, saveData
from JsonVersion import SpaceCluster, TrajectoryGenerate


st.title("空间聚类可视化")

if "timeClusterPath" not in st.session_state or not st.session_state.timeClusterPath:
    st.warning("请先进行时间泛化！")
    st.stop()

col1, col2, col3 = st.columns([1, 1, 1])
# Step 1: 配置参数
with col1:
    k = st.number_input("请输入k值", min_value=1, max_value=20, value=4, step=1)
with col2:
    generations = st.number_input("迭代代数 generations", min_value=1, value=10, step=1)
with col3:
    maxIters = st.number_input(
        "每代最大迭代次数 maxIters", min_value=1, value=20, step=1
    )

plot_type = st.radio("选择渲染方式", ["轨迹点", "轨迹线"])

# Step 2: 加载数据
if "timeClusterPath" not in st.session_state:
    st.warning("请先上传或生成时间聚类文件")
else:
    points = loadData(st.session_state.timeClusterPath)

    # Step 3: 执行空间聚类
    if st.button("运行空间聚类"):
        clustered_data = SpaceCluster.spaceCluster(k, points, generations, maxIters)

        # 保存结果
        parent_path = os.path.dirname(st.session_state.timeClusterPath)
        output_path = os.path.join(parent_path, "SpaceCluster.json")
        saveData(clustered_data, output_path)
        st.session_state.spaceClusterPath = output_path
        clustered_data = TrajectoryGenerate.trajectoryGenerate(clustered_data)
        parent_path = os.path.dirname(st.session_state.timeClusterPath)
        output_path = os.path.join(parent_path, "Trajectorys.json")
        saveData(clustered_data, output_path)
        st.session_state.spaceClusterTrajectoryPath = output_path
        tmp = st.success("空间聚类完成！")
        time.sleep(0.5)
        tmp.empty()

    # Step 4: 加载聚类结果并渲染地图
    if "spaceClusterTrajectoryPath" in st.session_state:
        clustered_data = loadData(st.session_state.spaceClusterTrajectoryPath)

        # 可选择要渲染的轨迹
        track_ids = [track["trackId"] for track in clustered_data]
        selected_tracks = st.multiselect("选择渲染的轨迹", track_ids, default=track_ids)

        # 地图中心设为所有轨迹的平均位置
        all_lats = []
        all_lons = []
        for track in clustered_data:
            if track["trackId"] in selected_tracks:
                for point in track["trajectory"]:
                    all_lats.append(point[0])
                    all_lons.append(point[1])

        if all_lats and all_lons:
            center_lat = sum(all_lats) / len(all_lats)
            center_lon = sum(all_lons) / len(all_lons)
        else:
            center_lat, center_lon = 0, 0

        m = folium.Map(
            location=[center_lat, center_lon], zoom_start=12, tiles="CartoDB positron"
        )

        # 渲染轨迹
        for track in clustered_data:
            if track["trackId"] not in selected_tracks:
                continue

            color = st.session_state.track_colors
            if plot_type == "轨迹点":
                for pt in track["trajectory"]:
                    folium.CircleMarker(
                        location=pt,
                        radius=15,
                        color=color[track["trackId"]],
                        fill=True,
                        tooltip=f"轨迹ID: {track['trackId']}",
                    ).add_to(m)
            else:  # 轨迹线
                folium.PolyLine(
                    track["trajectory"],
                    color=color[track["trackId"]],
                    weight=3,
                    tooltip=f"轨迹ID: {track['trackId']}",
                ).add_to(m)

        st_folium(m, width=700, height=500)
