import os
import sys
import subprocess
from pathlib import Path


def run(cmd: list):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(p.stdout)
    return p.returncode


def main():
    root = Path(__file__).resolve().parents[1]
    os.chdir(root)
    print("== Step1: 抓取与提取 ==")
    rc = run([sys.executable, "scripts/step1_fetch_data.py", "--years", "2000-2024", "--max_pages", "5", "--delay", "1.0"])
    if rc != 0:
        sys.exit(rc)
    print("== 检查数据就绪情况 ==")
    rc = run([sys.executable, "scripts/check_data_ready.py"])
    if rc != 0:
        print("数据检查未通过，请根据上面的提示完善数据源后重试。")
        sys.exit(rc)
    print("== Step2: 计算与回归 ==")
    rc = run([sys.executable, "scripts/step2_run_analysis.py"])
    if rc != 0:
        sys.exit(rc)
    print("== Step3: 出图与出表 ==")
    rc = run([sys.executable, "scripts/step3_report.py"])
    if rc != 0:
        sys.exit(rc)
    print("全部步骤完成。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
