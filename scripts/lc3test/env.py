# 环境配置

import os

# 定位项目根目录
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# 根据当前平台选择可执行文件名
EXE_SUFFIX = ".exe" if os.name == "nt" else ""
ASM_NAME = "lc3_asm" + EXE_SUFFIX
SIM_NAME = "lc3_sim" + EXE_SUFFIX


def find_build_dir(root_dir: str, asm_name: str, sim_name: str) -> str:
    """优先选择包含两项构建产物的目录，而非仅存在的目录。"""
    candidates = [os.path.join(root_dir, name) for name in ("cmake-build-debug", "build")]
    for candidate in candidates:
        if all(os.path.isfile(os.path.join(candidate, name)) for name in (asm_name, sim_name)):
            return candidate
    # 无完整产物时，保留默认 build 路径供运行器显示错误。
    return candidates[-1]


BUILD_DIR = find_build_dir(ROOT_DIR, ASM_NAME, SIM_NAME)
ASM_EXE = os.path.join(BUILD_DIR, ASM_NAME)
SIM_EXE = os.path.join(BUILD_DIR, SIM_NAME)

# 数据目录
TEST_CASE_DIR = os.path.join(ROOT_DIR, "test_case")
CONFIG_DIR = os.path.join(ROOT_DIR, "config")
ASM_SRC_DIR = os.path.join(TEST_CASE_DIR, "asm")
EXPECT_BIN_DIR = os.path.join(TEST_CASE_DIR, "bin")
EXPECT_SYM_DIR = os.path.join(TEST_CASE_DIR, "symbol")

# 输出目录
OUTPUT_DIR = os.path.join(TEST_CASE_DIR, "output")
TEMP_DIR = os.path.join(TEST_CASE_DIR, "temp")

# 分隔符数量
LABEL_NUM = 30