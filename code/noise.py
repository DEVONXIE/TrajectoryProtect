import pandas as pd
import numpy as np


def add_gaussian_noise(inputfile):
    # 设置隐私参数
    epsilon = 10.0  # 隐私预算（可以调整）
    sensitivity = 1  # 数据灵敏度（对计数而言，假设灵敏度为 1）
    delta = 1e-5  # 可能的失败概率，用于高斯噪声的计算

    # 计算高斯噪声的标准差
    sigma = np.sqrt(2 * np.log(1.25 / delta)) * sensitivity / epsilon
    # Laplace噪声
    # 设置隐私参数
    # epsilon = 1.0  # 隐私预算（可以调整）
    # sensitivity = 1  # 数据灵敏度（对于计数而言，假设灵敏度为 1）

    # # 计算拉普拉斯噪声的尺度参数 b
    # b = sensitivity / epsilon

    # 读取数据
    df = pd.read_csv(inputfile + ".csv")

    # 给 count 列添加差分高斯噪声
    df["Count"] = df["Count"] + np.random.normal(0, sigma, size=len(df))
    outputfile = inputfile + "_noisy"
    # 输出带有噪声的结果
    df.to_csv(outputfile + ".csv", index=False)
    print("已添加高斯噪声，结果已保存到", outputfile + ".csv")
    return outputfile
