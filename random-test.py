import argparse
import hashlib
import random
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path


CST = timezone(timedelta(hours=8))


def seed_from_string(s: str) -> int:
    h = hashlib.sha256(s.encode("utf-8")).hexdigest()
    return int(h, 16) % (2**32)


def load_participants(filepath: Path) -> list[str]:
    if not filepath.exists():
        print(f"名单文件不存在: {filepath}")
        sys.exit(1)

    lines = filepath.read_text(encoding="utf-8").strip().splitlines()
    participants = [line.strip() for line in lines if line.strip()]
    return participants


def main():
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

    participants = load_participants(args.file)

    if args.n > len(participants):
        print(f"抽取人数 ({args.n}) 超过参与者总数 ({len(participants)})")
        sys.exit(1)

    seed_int = seed_from_string(args.seed)
    random.seed(seed_int)

    winners = random.sample(participants, args.n)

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

    result_path = Path("result.txt")
    result_path.write_text(output + "\n", encoding="utf-8")
    print(f"\n结果已写入 {result_path.resolve()}")


if __name__ == "__main__":
    main()
