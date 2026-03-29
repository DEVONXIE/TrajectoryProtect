import json


def loadData(filePath):
    with open(filePath, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data


def saveData(data, filePath):
    with open(filePath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    print(f'"文件保存至 "{filePath}')
