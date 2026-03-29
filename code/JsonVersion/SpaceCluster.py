import pandas as pd
import numpy as np
import json


# 计算两个点之间的欧氏距离
def euclidanDist(a, b):
    return np.linalg.norm(a - b)


# 效用函数，各点到中心的负总距离
def utilityFunction(center, points):
    return -np.sum([euclidanDist(center, p) for p in points])


# # 指数机制选择中心点
# def exponentialMechanism(candidates, utilityFunc, epsilon, sensitivity, points):
#     scores = np.array([utilityFunc(c, points) for c in candidates])
#     probs = np.exp((epsilon * scores) / (2 * sensitivity))
#     probs /= probs.sum()
#     chosen = candidates[np.random.choice(len(candidates), p=probs)]

#     return chosen


# 初始化Kmeans中心点
def initCenters(k, coords):
    latMin, latMax = coords[:, 0].min(), coords[:, 0].max()
    lonMin, lonMax = coords[:, 1].min(), coords[:, 1].max()
    return np.column_stack(
        (np.random.uniform(latMin, latMax, k), np.random.uniform(lonMin, lonMax, k))
    )


#
def myKmeans(k, coords, maxIters=10):
    centers = initCenters(k, coords)

    for _ in range(maxIters):
        labels = [np.argmin([euclidanDist(p, c) for c in centers]) for p in coords]

        newCenters = []
        for i in range(k):
            clusterPoints = coords[np.array(labels) == i]
            if len(clusterPoints) == 0:
                newCenter = initCenters(1, coords)[0]
            else:
                newCenter = clusterPoints.mean(axis=0)
            newCenters.append(newCenter)
        centers = np.array(newCenters)
    return labels, centers


def spaceCluster(k, points, generations, maxIters):

    df = pd.DataFrame(points)

    df["lat"] = df["lat"].astype(float)
    df["lon"] = df["lon"].astype(float)
    df = df.groupby("timeClusterCenter")
    allResult = []

    for centerVal, group in df:
        coords = group[["lat", "lon"]].to_numpy()

        bestUtility = -np.inf
        bestLabels = None
        bestCenters = None

        for _ in range(generations):
            labels, centers = myKmeans(k, coords, maxIters)

            # 计算当代效用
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
