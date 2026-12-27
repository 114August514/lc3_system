# 用于运行器的调度

import os
import sys
import argparse
from typing import Optional
from lc3test import core, env, models, utils

# ===============================
# 0. 定义参数结构
# ===============================
class Arguments(argparse.Namespace):
    asm: bool
    sim: bool
    integ: bool
    all: bool
    filter: Optional[str]

# ===============================
# 1. 通用调度器
# ===============================
def run_suite(
        suite_name: str,                        # 调度器名称
        config_file: str,                       # TOML 配置文件路径
        ModelClass: type[models.TestCase],      # 使用的数据模型类
        RunnerClass: type[core.BaseRunner],     # 使用的执行器类
        filter: Optional[str]                   # 过滤器
    ) -> tuple[int, int]:                       # 输出：(passed_count, total_run_count)
    """通用的测试套件运行逻辑"""
    # 1. 加载配置文件
    raw_cases = utils.load_toml(config_file)
    if not raw_cases:
        return 0, 0

    print(f"\n{utils.Colors.INFO}=== Running {suite_name} ({len(raw_cases)}) ==={utils.Colors.ENDC}")

    # 开始准备并执行执行器
    passed_count = 0
    total_run_count = 0

    for case in raw_cases:
        name: str = case.get("name", "")
        file: str = case.get("file", "")

        # 2. 过滤逻辑（仅在传入该参数后进行筛选）
        if filter:
            key = filter.lower()
            if (key not in name.lower()) and (key not in file.lower()):
                continue

        # 3. 执行逻辑
        try:
            # A. 类型转换
            case_obj = ModelClass.from_toml_dict(case)

            # B. 实例化执行器
            runner = RunnerClass(case_obj)

            # C. 运行执行器
            if runner.run():
                passed_count += 1

            total_run_count += 1

        except Exception as e:
            print(f"{utils.Colors.FAIL}[Error] Case '{name}': {e}{utils.Colors.ENDC}")
            total_run_count += 1

    return passed_count, total_run_count

# ===============================
# 2. 主入口
# ===============================
def main() -> int:
    # a. 创建解析器
    parser = argparse.ArgumentParser(description="LC-3 System Test Suite")

    # b. 添加命令行参数
    # b.1 可选位置参数
    parser.add_argument("filter", nargs="?", help="Filter tests by name or filename")

    # b.2 可选参数(开关性质)
    parser.add_argument("--asm", action="store_true", help="Run Assembler Tests")
    parser.add_argument("--sim", action="store_true", help="Run Simulator Tests")
    parser.add_argument("--integ", action="store_true", help="Run Integration Tests")
    parser.add_argument("--all", action="store_true", help="Run All Tests")

    # c. 解析命令行参数并处理
    args = parser.parse_args(namespace=Arguments())

    # c.1 环境检查
    missing = []
    if not os.path.exists(env.ASM_EXE):
        missing.append(f"Assembler ({env.ASM_EXE})")
    if not os.path.exists(env.SIM_EXE):
        missing.append(f"Simulator ({env.SIM_EXE})")

    if missing:
        print(f"{utils.Colors.FAIL}[System Error] Executables not found:{utils.Colors.ENDC}")
        for miss in missing:
            print(f"  - {miss}")
        print("Please build the project first")
        return 1

    # c.2 处理无参数（默认情况）
    if not (args.asm or args.sim or args.integ):
        args.all = True

    total_pass = 0
    total_run = 0

    # c.3 调度已选中的测试套件，配置错误不能被其他成功套件掩盖。
    suites = [
        (args.asm or args.all, "Assembler Tests", "test_asm.toml",
         models.AsmCase, core.AssemblerRunner),
        (args.sim or args.all, "Simulator Tests", "test_sim.toml",
         models.SimCase, core.SimulatorRunner),
        (args.integ or args.all, "Integration Tests", "test_integ.toml",
         models.IntegrationCase, core.IntegrationRunner),
    ]
    config_errors = 0
    for selected, suite_name, filename, model, runner in suites:
        if not selected:
            continue
        try:
            passed, total = run_suite(
                suite_name, os.path.join(env.CONFIG_DIR, filename),
                model, runner, args.filter,
            )
        except utils.ConfigError as exc:
            config_errors += 1
            print(f"{utils.Colors.FAIL}[Config Error] {suite_name}: {exc}"
                  f"{utils.Colors.ENDC}", file=sys.stderr)
            continue
        total_pass += passed
        total_run += total

    # d 评估与报告
    if config_errors:
        print(f"Test run incomplete: {config_errors} selected suite(s) could not be loaded.",
              file=sys.stderr)
        if total_run:
            print(f"Executed tests: {total_pass}/{total_run} Passed (incomplete).")
        return 1

    if total_run == 0:
        print("No tests found.")
        return 0
    
    print("-" * env.LABEL_NUM)
    
    summary_color = utils.Colors.PASS if total_pass == total_run else utils.Colors.FAIL
    print(f"Total Summary: {summary_color} {total_pass}/{total_run} Passed.{utils.Colors.ENDC}")

    return 0 if total_pass == total_run else 1

if __name__ == "__main__":
    sys.exit(main())
