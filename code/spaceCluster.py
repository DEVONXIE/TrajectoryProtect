import random
import pandas as pd
from sklearn.cluster import KMeans
import numpy as np


def distant(x, y):
    return np.linalg.norm(x - y)


def mean_dist(cluster, coordinates):
    dist = 0
    for coordinate in coordinates:
        dist += distant(coordinate, cluster)
    return (len(coordinates) - 1) / dist if dist > 0 else 0


def k_medois(coordinates, k, max_iters=50):
    centersInfo = []
    for _ in range(max_iters):
        centroids = coordinates[random.sample(range(len(coordinates)), k)]
        clusters = np.zeros(len(coordinates))
        for i, point in enumerate(coordinates):
            distances = np.linalg.norm(point - centroids, axis=1)
            clusters[i] = np.argmin(distances)
        score = 0
        for j in range(k):
            pointsInCluster = coordinates[clusters == j]
            score += mean_dist(centroids[j], pointsInCluster)
        result = {
            "clusters": centroids.tolist(),  # 聚类中心坐标
            "score": score,  # 聚类得分
            "assign": clusters.tolist(),  # 每个点的簇分配
        }
        centersInfo.append(result)
    # 选择得分最高的聚类结果
    bestResult = max(centersInfo, key=lambda x: x["score"])  # 最小得分最优

    # 提取每个点的聚类标签
    finalAssignments = bestResult["assign"]

    # 提取每个点所属中心的经纬度
    finalCentroids = bestResult["clusters"]

    # 返回最终聚类标签和中心点经纬度
    return finalAssignments, finalCentroids


def Kchoose(coordinates):
    if len(coordinates) >= 3:
        return 2
    else:
        return 1


def spaceCluster(inputfile):
    # 读取数据
    df = pd.read_csv(
        inputfile + ".csv",
        header=None,
        names=[
            "TrackID",
            "Latitude",
            "Longitude",
            "Timestamp",
            "RelativeTime",
            "Cluster",
            "TimeClustered",
        ],
        skiprows=1,
    )
    df["Latitude"] = pd.to_numeric(df["Latitude"], errors="coerce")
    df["Longitude"] = pd.to_numeric(df["Longitude"], errors="coerce")
    final_results = []

    # 对每个时间聚类中心进行处理
    grouped = df.groupby("TimeClustered")
    for name, group in grouped:
        coordinates = group[["Latitude", "Longitude"]].values
        finalAssignments, finalCentroids = k_medois(coordinates, k=Kchoose(coordinates))
        # 将聚类标签（ClusterID）添加到group
        group["SpaceClusterID"] = finalAssignments

        # 将聚类中心作为额外列添加到group
        # 将聚类中心复制给每个点，方便后续使用
        centroids_df = pd.DataFrame(
            finalCentroids, columns=["Centroid_Latitude", "Centroid_Longitude"]
        )
        centroids_df["SpaceClusterID"] = range(
            len(finalCentroids)
        )  # 给每个聚类中心编号

        # 合并原来的group和centroids_df，添加聚类中心信息
        group_with_centroids = pd.merge(
            group, centroids_df, on="SpaceClusterID", how="left"
        )

        # 将结果添加到final_results中
        final_results.append(group_with_centroids)

    # 合并所有group并保存结果
    final_df = pd.concat(final_results, axis=0)
    outputfile = inputfile + "_spaceClustered"
    # 保存最终结果到CSV文件
    final_df.to_csv(outputfile + ".csv", index=False)

    print(f"聚类标签和聚类中心添加成功，结果已保存为 {outputfile}")
    return outputfile


spaceCluster("combined_tracks_timeClustered")
