import pandas as pd
import numpy as np


# 欧氏距离
def euclidanDist(a, b):
    return np.linalg.norm(a - b)


# 原来的效用函数
def utilityFunction(center, points):
    return -np.sum([euclidanDist(center, p) for p in points])


# 生成一个随机初始化的k-means中心
def initCenters(k, coords):
    lat_min, lat_max = coords[:, 0].min(), coords[:, 0].max()
    lon_min, lon_max = coords[:, 1].min(), coords[:, 1].max()
    return np.column_stack(
        (np.random.uniform(lat_min, lat_max, k), np.random.uniform(lon_min, lon_max, k))
    )


def kmeansOneIteration(k, coords, max_iters=10):
    centers = initCenters(k, coords)

    for _ in range(max_iters):
        # 分配簇
        labels = [np.argmin([euclidanDist(p, c) for c in centers]) for p in coords]
        # 更新中心
        new_centers = []
        for i in range(k):
            cluster_points = coords[np.array(labels) == i]
            if len(cluster_points) == 0:
                # 簇为空，随机初始化
                new_center = initCenters(1, coords)[0]
            else:
                # K-means平均值
                new_center = cluster_points.mean(axis=0)
            new_centers.append(new_center)
        centers = np.array(new_centers)
    return labels, centers


def spaceCluster(k, points, epsilon=1.0, generations=10, max_iters=10):
    df = pd.DataFrame(points)
    df["lat"] = df["lat"].astype(float)
    df["lon"] = df["lon"].astype(float)
    allResult = []

    df_grouped = df.groupby("timeClusterCenter")

    for centerVal, group in df_grouped:
        coords = group[["lat", "lon"]].to_numpy()

        # 多代K-means，记录效用
        bestUtility = -np.inf
        bestLabels = None
        bestCenters = None

        for _ in range(generations):
            labels, centers = kmeansOneIteration(k, coords, max_iters)
            # 计算当前代的效用
            utility = sum(
                [
                    utilityFunction(centers[label], [coords[i]])
                    for i, label in enumerate(labels)
                ]
            )
            if utility > bestUtility:
                bestUtility = utility
                bestLabels = labels
                bestCenters = centers

        # 保存结果
        centerCoords = [bestCenters[label] for label in bestLabels]
        resultGroup = group.copy()
        resultGroup["spaceClusterLabel"] = bestLabels
        resultGroup["spaceClusterCenter"] = centerCoords
        resultGroup["spaceClusterCenter"] = resultGroup["spaceClusterCenter"].apply(
            lambda x: list(x)
        )
        allResult.append(resultGroup)

    dfCluster = pd.concat(allResult, ignore_index=True)
    return dfCluster.to_dict(orient="records")
