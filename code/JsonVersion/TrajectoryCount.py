import numpy as np
from scipy.stats import truncnorm


def trajectoryToStr(trajectorys):
    return ",".join(f"{lat:.6}:{lng:.6}" for lat, lng in trajectorys)


def trajectoryCount(data):
    strTraject = [trajectoryToStr(item["trajectory"]) for item in data]

    resultMap = {}

    for i, tStr in enumerate(strTraject):
        matched = False

        for key in resultMap:
            if tStr in key:
                resultMap[key]["count"] += 1
                matched = True
                break
            elif key in tStr:
                resultMap[tStr] = {
                    "count": resultMap[key]["count"] + 1,
                    "trajectory": data[i]["trajectory"],
                }
                del resultMap[key]
                matched = True
                break

        if not matched:
            resultMap[tStr] = {"count": 1, "trajectory": data[i]["trajectory"]}

    result = list(resultMap.values())

    return result


def addNoisy(data, epsilon=1.0, delta=1e-5):
    # 高斯噪声灵敏度
    sensitivity = 1
    sigma = sensitivity * np.sqrt(2 * np.log(1.25 / delta)) / epsilon
    for item in data:  # 遍历列表里的每个字典
        # 使用截断高斯分布，保证 noisyCount > 0
        count = item["count"]
        a, b = -count / sigma, np.inf  # 截断下限
        noise = truncnorm(a, b, loc=0, scale=sigma).rvs()
        item["count"] = count + noise
    return data
