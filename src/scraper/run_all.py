"""
MODULE ENTRYPOINT: BỘ THU THẬP DỮ LIỆU BẤT ĐỘNG SẢN CAFELAND
Học phần: Lập trình Phân tích Dữ liệu (Final Project)

Cho phép chạy độc lập hoặc tích hợp trong quy trình kiểm thử:
    python -m src.scraper.run_all --check
    python -m src.scraper.run_all --step 0
    python -m src.scraper.run_all --test-parse
"""
import sys
import subprocess
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPTS_DIR = ROOT / "scripts"

def run_step(step_num):
    step_files = {
        0: "step0_check_robots.py",
        1: "step1_connect_and_save.py",
        2: "step2_inspect_structure.py",
        3: "step3_find_pagination.py",
        4: "step4_test_parse.py",
        5: "step5_collect_seeds.py",
        6: "step6_run_scraper.py"
    }
    filename = step_files.get(step_num)
    if not filename:
        print(f"Bước {step_num} không tồn tại. Chọn từ 0 đến 6.")
        return
    file_path = SCRIPTS_DIR / filename
    print(f"\n=======================================================")
    print(f" Đang thực thi Bước {step_num}: {filename}")
    print(f"=======================================================\n")
    result = subprocess.run([sys.executable, str(file_path)], check=False)
    if result.returncode != 0:
        print(f"Bước {step_num} kết thúc với mã lỗi {result.returncode}.")
        sys.exit(result.returncode)

def main():
    parser = argparse.ArgumentParser(description="CafeLand Data Scraper Runner")
    parser.add_argument("--step", type=int, choices=range(0, 7), help="Chạy một bước cụ thể (0-6)")
    parser.add_argument("--check", action="store_true", help="Kiểm tra môi trường và robots.txt (Bước 0)")
    parser.add_argument("--test-parse", action="store_true", help="Kiểm thử selector và parsing (Bước 2 & 4)")
    args = parser.parse_args()

    if args.check:
        run_step(0)
    elif args.test_parse:
        run_step(2)
        run_step(4)
    elif args.step is not None:
        run_step(args.step)
    else:
        print("CafeLand Scraper Runner")
        print("Sử dụng: python run_all.py --help")
        print("Chạy kiểm tra robots: python run_all.py --check")
        print("Chạy từng bước: python run_all.py --step <0-6>")

if __name__ == "__main__":
    main()
