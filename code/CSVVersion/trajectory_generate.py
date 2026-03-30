import pandas as pd


def trajectory_generate(inputfile):

    df = pd.read_csv(inputfile + ".csv")
    clustered_trajectory = []
    # 按轨迹编号分组
    grouped = df.groupby("TrackID")
    # 遍历每个分组
    for track_id, group in grouped:
        # 按相对时间戳排序
        group = group.sort_values("TimeClustered")
        trajectory_centroids = []
        # 访问分组内的轨迹点
        for _, row in group.iterrows():
            # 提取聚类中心的经纬度信息
            centroid = (row["Centroid_Latitude"], row["Centroid_Longitude"])
            trajectory_centroids.append(centroid)
        # 将这条轨迹的聚类中心记录下来
        clustered_trajectory.append(
            {"TrackID": track_id, "Trajectory": trajectory_centroids}  # 聚类中心轨迹
        )
    # 将结果转为DataFrame
    clustered_trajectory_df = pd.DataFrame(clustered_trajectory)
    outputfile = inputfile + "_trajectory"
    # 保存结果到新的CSV文件
    clustered_trajectory_df.to_csv(outputfile + ".csv", index=False)

    print(f"聚类中心轨迹已保存为 '{outputfile}'")
    return outputfile
