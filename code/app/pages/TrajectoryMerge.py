import streamlit as st
import folium
from streamlit_folium import st_folium
import pandas as pd
import random
import sys
import os
import json
import time
import copy

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from JsonVersion.DataLoadAndSave import loadData, saveData
from JsonVersion.TrajectoryCount import trajectoryCount, addNoisy, trajectoryToStr

st.title("轨迹合并 & 差分隐私可视化")

# Step 1: 加载空间聚类轨迹数据
if "spaceClusterTrajectoryPath" not in st.session_state:
    st.warning("请先生成空间聚类轨迹数据")
else:
    raw_data = loadData(st.session_state.spaceClusterTrajectoryPath)

    # Step 2: 合并轨迹
    if st.button("合并轨迹"):
        merged_data = trajectoryCount(raw_data)
        parent_path = os.path.dirname(st.session_state.timeClusterPath)
        merged_path = os.path.join(parent_path, "TrajectorysCount.json")
        saveData(merged_data, merged_path)
        st.session_state.mergedTrajectoryPath = merged_path
        tmp = st.success("轨迹合并完成！")
        time.sleep(0.5)
        tmp.empty()

    # Step 3: 加载合并结果并生成随机颜色
    if "mergedTrajectoryPath" in st.session_state:
        merged_data = loadData(st.session_state.mergedTrajectoryPath)

        # 随机生成轨迹颜色
        track_colors = {}
        if "merged_track_colors" not in st.session_state:
            for i, track in enumerate(merged_data):
                track_colors[i] = "#{:06x}".format(random.randint(0, 0xFFFFFF))
            st.session_state.merged_track_colors = track_colors
        track_colors = st.session_state.merged_track_colors
        # Step 4: 选择绘制方式
        plot_type = st.radio("选择渲染方式", ["轨迹点", "轨迹线"])
        selected_tracks = st.multiselect(
            "选择渲染的轨迹",
            list(range(len(merged_data))),
            default=list(range(len(merged_data))),
        )

        # Step 5: 地图中心
        lats, lons = [], []
        for i in selected_tracks:
            for pt in merged_data[i]["trajectory"]:
                lats.append(pt[0])
                lons.append(pt[1])
        center_lat = sum(lats) / len(lats) if lats else 0
        center_lon = sum(lons) / len(lons) if lons else 0

        m = folium.Map(
            location=[center_lat, center_lon], zoom_start=13, tiles="CartoDB positron"
        )

        # 绘制轨迹
        for i in selected_tracks:
            track = merged_data[i]
            color = track_colors[i]
            if plot_type == "轨迹点":
                for pt in track["trajectory"]:
                    folium.CircleMarker(
                        location=pt,
                        radius=15,
                        color=color,
                        fill=True,
                        fill_color=color,
                        tooltip=f"轨迹ID: {i}",
                    ).add_to(m)
            else:
                folium.PolyLine(
                    track["trajectory"], color=color, weight=3, tooltip=f"轨迹ID: {i}"
                ).add_to(m)

        st_folium(m, width=700, height=500)

        # Step 6: 差分隐私噪声
        st.subheader("差分隐私设置")
        epsilon = st.number_input("ε (epsilon)", min_value=0.01, value=1.0, step=0.01)
        delta = st.number_input("δ (delta)", min_value=1e-10, value=1e-5, format="%.1e")

        if st.button("加噪并保存"):
            data = copy.deepcopy(merged_data)
            noisy_data = addNoisy(merged_data, epsilon, delta)
            parent_path = os.path.dirname(st.session_state.timeClusterPath)
            noisy_path = os.path.join(parent_path, "TrajectorysWithNoisy.json")
            saveData(noisy_data, noisy_path)
            st.session_state.noisyTrajectoryPath = noisy_path
            st.session_state.data = data
            st.session_state.noisy_data = noisy_data
            tmp = st.success("加入噪声完成！")
            time.sleep(0.5)
            tmp.empty()
        # Step 7: 展示表格
        if (
            "noisyTrajectoryPath" in st.session_state
            and "data" in st.session_state
            and "noisy_data" in st.session_state
        ):
            table_data = []
            data = st.session_state.data
            noisy_data = st.session_state.noisy_data
            for i, track in enumerate(data):
                noisy_count = noisy_data[i]["count"]
                original_count = track["count"]
                table_data.append(
                    {"轨迹ID": i, "原始Count": original_count, "加噪Count": noisy_count}
                )
            df_table = pd.DataFrame(table_data)
            st.subheader("原始Count vs 加噪Count")
            st.dataframe(df_table)
