# 抽奖脚本使用说明

## 命令格式

```bash
python random-test.py --seed <种子> [-n <人数>] [-f <名单文件>]
```

## 参数

| 参数 | 必填 | 默认值 | 说明 |
|---|---|---|---|
| `--seed` | 是 | — | 随机种子（云湖每日密文） |
| `-n` | 否 | `1` | 抽取人数 |
| `-f`, `--file` | 否 | `participants.txt` | 参与者名单文件路径 |

## 参与名单文件格式

纯文本文件，每行一个名字，空行和前后空格会自动忽略。

示例 `participants.txt`：
```
张三
李四
王五
赵六
```

## 使用示例

### 抽 1 人（默认）

```bash
python random-test.py --seed "2024-07-08云湖密文abc123"
```

### 抽 3 人

```bash
python random-test.py --seed "2024-07-08云湖密文abc123" -n 3
```

### 抽 2 人，使用自定义名单

```bash
python random-test.py --seed "2024-07-08云湖密文abc123" -n 2 -f candidates.txt
```

### 查看帮助

```bash
python random-test.py --help
```

## 输出

### 终端打印

```
抽奖时间: 2026-07-08 17:48:01 CST
随机种子: 2024-07-08云湖密文abc123
名单文件: D:\projects_learn\rand-for-draw\participants.txt
参与者总数: 4
抽取人数: 1
中奖者:
  1. 王五

结果已写入 D:\projects_learn\rand-for-draw\result.txt
```

### 文件留档

`result.txt` 内容与终端打印完全一致，保存在脚本所在目录。

## 注意事项

- 种子字符串完全相同 → 名单完全相同 → 结果完全可复现。可用于事后验证公平性。
- 抽取人数不能超过名单总人数，否则脚本会报错退出。
- 每次运行会覆盖上一次的 `result.txt`，如需保留请自行备份。
