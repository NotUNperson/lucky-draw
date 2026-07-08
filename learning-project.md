# random-test.py 脚本详解

---

## 整体结构

```
import → 常量 → 工具函数 → main() → 入口守卫
```

脚本从命令行接收参数，读取参与者文件，用加密哈希将种子字符串转为确定性整数，然后从名单中抽取指定人数，结果同时打印到终端并写入文件。

---

## 逐行解析

### 1. 导入模块（第 1-6 行）

```python
import argparse      # 解析命令行参数，如 --seed、-n、-f
import hashlib       # 提供 SHA-256 等加密哈希算法
import random        # 伪随机数生成器
import sys           # 与解释器交互，这里用于 exit(1) 退出程序
from datetime import datetime, timezone, timedelta   # 获取当前时间，处理时区
from pathlib import Path    # 面向对象的文件路径操作
```

### 2. 定义时区常量（第 9 行）

```python
CST = timezone(timedelta(hours=8))
```

`timezone(timedelta(hours=8))` 创建 UTC+8 时区对象（中国标准时间 CST）。
Python 的 `datetime.now()` 默认不带时区信息；传入 `CST` 可以生成带时区的时间戳，输出更明确。

### 3. 种子字符串转换为固定整数（第 12-14 行）

```python
def seed_from_string(s: str) -> int:
    h = hashlib.sha256(s.encode("utf-8")).hexdigest()
    return int(h, 16) % (2**32)
```

**为什么不能直接用 `random.seed("字符串")`？**

`random.seed()` 接收字符串时，内部调用 Python 内置的 `hash()` 函数将其转为整数。但 Python 3.x 默认启用 `PYTHONHASHSEED` 随机化——每次启动 Python 进程时，字符串的 hash 值都可能不同。这意味着同一台机器、同一个种子字符串，两次运行可能得到不同的 hash 值，进而导致不同的抽奖结果。这违反了"可复现、可验证"的需求。

**SHA-256 方案的工作原理：**

1. `s.encode("utf-8")` — 将字符串转为 UTF-8 字节序列
2. `hashlib.sha256(...)` — 对字节序列计算 SHA-256 哈希，得到 256 位（32 字节）的哈希对象
3. `.hexdigest()` — 转为 64 个字符的十六进制字符串，如 `"a1b2c3..."`
4. `int(h, 16)` — 将十六进制字符串转为十进制整数（可能非常大，约 2^256）
5. `% (2**32)` — 对 2^32 取模，将值限制在 0 到 2^32-1 范围内，符合 `random.seed()` 的整数种子要求

SHA-256 是确定性算法——同一个输入永远产生同一个哈希值，不受 `PYTHONHASHSEED` 影响，保证跨进程、跨机器结果一致。

### 4. 读取参与者名单（第 17-24 行）

```python
def load_participants(filepath: Path) -> list[str]:
    if not filepath.exists():
        print(f"名单文件不存在: {filepath}")
        sys.exit(1)

    lines = filepath.read_text(encoding="utf-8").strip().splitlines()
    participants = [line.strip() for line in lines if line.strip()]
    return participants
```

**处理细节：**

- `filepath.exists()` — 先检查文件是否存在，不存在则报错退出（`sys.exit(1)` 返回码 1 表示异常退出）
- `.read_text(encoding="utf-8")` — 一次性读取整个文件为字符串，显式指定 UTF-8 编码
- `.strip()` — 去除首尾空行（避免末尾换行产生空字符串）
- `.splitlines()` — 按换行符拆分为行列表，比 `.split("\n")` 更健壮（它同时处理 `\r\n` 和 `\n`）
- `[line.strip() for line in lines if line.strip()]` — 列表推导式：对每行去前后空格，并过滤掉空行（空行去空格后为空字符串，是 falsy 值，`if line.strip()` 将其排除）

### 5. 命令行参数解析（第 28-37 行）

```python
parser = argparse.ArgumentParser(description="抽奖脚本")
parser.add_argument("--seed", required=True, help="随机种子（云湖每日密文）")
parser.add_argument("-n", type=int, default=1, help="抽取人数，默认 1")
parser.add_argument(
    "-f", "--file",
    type=Path,
    default=Path("participants.txt"),
    help="参与者名单文件，每行一人，默认 participants.txt",
)
args = parser.parse_args()
```

**`argparse` 做了什么：**
- 自动生成 `--help` 帮助信息
- `--seed`：必填参数，不传会报错提示
- `-n`：可选整数参数，默认 1。`type=int` 会自动将输入转为 int，非数字会报错
- `-f / --file`：可选路径参数，`type=Path` 自动转为 `pathlib.Path` 对象，默认值是 `Path("participants.txt")`
- `parser.parse_args()` 解析 `sys.argv`，返回一个命名空间对象 `args`，通过 `args.seed`、`args.n`、`args.file` 访问

### 6. 校验人数（第 41-43 行）

```python
if args.n > len(participants):
    print(f"抽取人数 ({args.n}) 超过参与者总数 ({len(participants)})")
    sys.exit(1)
```

不能从 3 个人里抽 5 个人——这是无放回的 `random.sample` 的硬限制，提前报错比运行时崩溃更友好。

### 7. 设置随机种子并抽取（第 45-48 行）

```python
seed_int = seed_from_string(args.seed)
random.seed(seed_int)
winners = random.sample(participants, args.n)
```

- `random.seed(seed_int)` — 初始化伪随机数生成器的状态。相同种子 → 相同随机序列。
- `random.sample(population, k)` — 从 `population` 中**无放回**随机抽取 `k` 个元素，返回列表。和 `random.choice` 的区别：`choice` 只抽一个；多次调用 `choice` 可能重复抽到同一个人。`sample` 保证不重复。

### 8. 组装输出内容（第 50-63 行）

```python
timestamp = datetime.now(CST).strftime("%Y-%m-%d %H:%M:%S CST")

output_lines = [
    f"抽奖时间: {timestamp}",
    f"随机种子: {args.seed}",
    f"名单文件: {args.file.resolve()}",
    f"参与者总数: {len(participants)}",
    f"抽取人数: {args.n}",
    f"中奖者:",
]
for i, w in enumerate(winners, 1):
    output_lines.append(f"  {i}. {w}")

output = "\n".join(output_lines)
print(output)
```

- `datetime.now(CST)` — 获取当前时间，使用之前定义的 UTC+8 时区
- `.strftime(...)` — 将时间格式化为人类可读字符串
- `args.file.resolve()` — 将相对路径转为绝对路径，方便留档时明确文件位置
- `enumerate(winners, 1)` — 同时获取索引和值，第二个参数 `1` 表示从 1 开始计数，而不是默认的 0
- `"\n".join(output_lines)` — 用换行符拼接列表为一个大字符串

### 9. 写入结果文件（第 66-68 行）

```python
result_path = Path("result.txt")
result_path.write_text(output + "\n", encoding="utf-8")
print(f"\n结果已写入 {result_path.resolve()}")
```

- `Path("result.txt")` 是相对于当前工作目录的路径
- `write_text()` 一次性写入（会覆盖已有文件），显式 UTF-8 编码
- 末尾补一个 `\n` 是 POSIX 惯例，让文件以换行结尾

### 10. 入口守卫（第 71-72 行）

```python
if __name__ == "__main__":
    main()
```

当文件被 `python random-test.py` 直接运行时，`__name__` 的值是 `"__main__"`，条件成立，执行 `main()`。<br>
当文件被 `import random-test` 作为模块导入时，`__name__` 的值是 `"random-test"`，条件不成立，不会自动运行——这样可以安全地复用其中的函数而不触发脚本逻辑。

---

## 关键知识点总结

| 知识点 | 对应的代码位置 |
|---|---|
| `PYTHONHASHSEED` 陷阱 | `seed_from_string()` 函数 |
| SHA-256 确定性哈希 | `hashlib.sha256()` + `hexdigest()` |
| 列表推导式 + 过滤 | `load_participants()` 中的 `[line.strip() for line in lines if line.strip()]` |
| `argparse` 命令行参数 | `main()` 前半部分 |
| `random.seed()` + `random.sample()` | `main()` 第 45-48 行 |
| `pathlib.Path` 文件操作 | `load_participants()` 和文件写入 |
| `datetime` 时区处理 | `CST` 常量 + `datetime.now(CST)` |
| `if __name__ == "__main__"` 入口守卫 | 文件末尾 |
| `sys.exit(1)` 错误退出 | 两处异常分支 |

---

## 用法回顾

```bash
# 抽 1 人，默认名单 participants.txt
python random-test.py --seed "云湖密文"

# 抽 3 人，指定名单文件
python random-test.py --seed "xxx" -n 3 -f candidates.txt

# 查看帮助
python random-test.py --help
```
