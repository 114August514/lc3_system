# LC-3 System

LC-3（Little Computer 3）汇编器与模拟器系统。本项目使用 C++ 实现了一个完整的 LC-3 开发工具链，包括汇编器（Assembler）和模拟器（Simulator）。

## 项目结构

```
.
├── CMakeLists.txt       # CMake 构建配置文件
├── include/             # 头文件目录
│   ├── assembler/       # 汇编器头文件
│   │   └── assembler.h
│   ├── common/          # 通用类型和工具
│   │   ├── types.h      # 数据类型定义
│   │   └── utils.h      # 工具函数
│   └── simulator/       # 模拟器头文件
│       └── lc3_vm.h
├── src/                 # 源代码目录
│   ├── assembler/       # 汇编器实现
│   │   └── assembler.cpp
│   ├── simulator/       # 模拟器实现
│   │   └── lc3_vm.cpp
│   ├── main_asm.cpp     # 汇编器入口
│   └── main_sim.cpp     # 模拟器入口
├── config/              # 测试配置文件
│   ├── test_asm.toml    # 汇编器测试配置
│   ├── test_sim.toml    # 模拟器测试配置
│   └── test_integ.toml  # 集成测试配置
├── scripts/             # 测试脚本
│   └── run.py           # 测试运行器
├── test_case/           # 测试用例
│   ├── asm/             # 汇编源代码
│   ├── bin/             # 二进制机器码
│   ├── symbol/          # 符号表
│   └── lab/             # 实验参考代码
└── report/              # 实验报告
```

## 功能特性

### 汇编器 (lc3_asm)
- 支持 LC-3 全部指令集（ADD, AND, NOT, BR, JMP, JSR, JSRR, LD, LDI, LDR, LEA, ST, STI, STR, TRAP, RET 等）
- 支持伪指令（.ORIG, .FILL, .BLKW, .STRINGZ, .END）
- 两遍扫描汇编：第一遍建立符号表，第二遍生成机器码
- 调试模式：输出每条指令的地址和机器码
- 完整的错误检测和报告

### 模拟器 (lc3_sim)
- 支持加载 .bin 二进制文件
- 完整的 LC-3 指令集模拟
- 支持 TRAP 系统调用（GETC, OUT, PUTS, IN, PUTSP, HALT）
- 调试功能：
  - 断点设置
  - 单步执行
  - 寄存器和内存查看
  - 指令计数
- 支持初始化寄存器和内存

## 构建

### 前置要求
- CMake 3.31 或更高版本
- C++ 编译器（支持 C++17）
- GCC/MinGW/Clang

### 编译步骤

```bash
# 创建构建目录
mkdir build && cd build

# 生成构建文件
cmake ..

# 编译
cmake --build .
```

编译成功后会生成两个可执行文件：
- `lc3_asm` - 汇编器
- `lc3_sim` - 模拟器

## 使用说明

### 汇编器

```bash
# 基本用法
lc3_asm <input.asm> <output.bin>

# 调试模式（输出机器码）
lc3_asm <input.asm> <output.bin> -d
```

**示例：**
```bash
lc3_asm test_case/asm/fibonacci.asm output/fibonacci.bin
```

### 模拟器

```bash
# 基本用法
lc3_sim <bin_file>

# 完整参数
lc3_sim <bin_file> [options]
```

**可用参数：**
| Parameter | Description |
| :--- | :--- |
| `-pc <addr>` | 设置初始 PC 值 |
| `-reg <id> <val>` | 设置寄存器值（id: 0-7 为 R0-R7，8 为 PC） |
| `-mem <addr> <val>` | 设置内存值 |
| `-break <addr>` | 在指定地址设置断点 |
| `-d` | 启用交互式调试模式 |

**交互式调试命令：**
| Command | Description |
| :--- | :--- |
| `s` | 单步执行 |
| `c` | 继续运行 |
| `p` | 打印寄存器状态 |
| `m <addr>` | 查看内存地址内容 |
| `q` | 退出 |

**示例：**
```bash
# 运行程序
lc3_sim output/fibonacci.bin

# 交互式调试
lc3_sim output/fibonacci.bin -d

# 设置断点运行
lc3_sim output/fibonacci.bin -break x3010
```

## 测试

项目提供了基于 Python 的测试框架，位于 `scripts/` 目录下。

### 运行测试

```bash
cd scripts

# 运行所有测试
python run.py

# 仅运行汇编器测试
python run.py --asm

# 仅运行模拟器测试
python run.py --sim

# 仅运行集成测试
python run.py --integ

# 按名称过滤测试
python run.py fibonacci
```

### 测试用例

测试用例位于 `test_case/` 目录下，包括：

**基础指令测试：**
- `test_add.asm` - 加法指令测试
- `test_and_not.asm` - 逻辑运算测试
- `test_branch.asm` - 分支跳转测试
- `test_jump.asm` - 无条件跳转测试
- `test_load_store.asm` - 数据存取测试
- `test_subroutine.asm` - 子程序调用测试

**算法测试：**
- `fibonacci.asm` - 斐波那契数列
- `multiplication.asm` - 乘法实现
- `string_length.asm` - 字符串长度计算
- `stack_operations.asm` - 栈操作测试
- `recursion.asm` - 递归调用测试

## LC-3 指令集参考

### 算术逻辑指令
| 指令 | 格式 | 描述 |
| :--- | :--- | :--- |
| ADD | `ADD DR, SR1, SR2` | DR = SR1 + SR2 |
| ADD | `ADD DR, SR1, imm5` | DR = SR1 + imm5 |
| AND | `AND DR, SR1, SR2` | DR = SR1 & SR2 |
| AND | `AND DR, SR1, imm5` | DR = SR1 & imm5 |
| NOT | `NOT DR, SR` | DR = ~SR |

### 数据传输指令
| 指令 | 格式 | 描述 |
| :--- | :--- | :--- |
| LD | `LD DR, LABEL` | DR = MEM[PC + offset] |
| LDI | `LDI DR, LABEL` | DR = MEM[MEM[PC + offset]] |
| LDR | `LDR DR, BaseR, offset6` | DR = MEM[BaseR + offset] |
| LEA | `LEA DR, LABEL` | DR = PC + offset |
| ST | `ST SR, LABEL` | MEM[PC + offset] = SR |
| STI | `STI SR, LABEL` | MEM[MEM[PC + offset]] = SR |
| STR | `STR SR, BaseR, offset6` | MEM[BaseR + offset] = SR |

### 控制流指令
| 指令 | 格式 | 描述 |
| :--- | :--- | :--- |
| BR | `BRnzp LABEL` | 条件分支（n=负, z=零, p=正） |
| JMP | `JMP BaseR` | 无条件跳转到 BaseR |
| RET | `RET` | 返回（JMP R7） |
| JSR | `JSR LABEL` | 子程序调用 |
| JSRR | `JSRR BaseR` | 子程序调用（寄存器） |

### 系统调用
| 指令 | 描述 |
| :--- | :--- |
| TRAP x20 (GETC) | 读取一个字符 |
| TRAP x21 (OUT) | 输出一个字符 |
| TRAP x22 (PUTS) | 输出字符串 |
| TRAP x23 (IN) | 提示并读取字符 |
| TRAP x24 (PUTSP) | 输出压缩字符串 |
| TRAP x25 (HALT) | 停机 |

## 许可证

本项目仅供学习和教学使用。

## 参考资料

- [LC-3 ISA 规范](https://www.cs.utexas.edu/users/fussell/courses/cs310h/lectures/Lecture_10-310h.pdf)
- [Introduction to Computing Systems: From Bits and Gates to C and Beyond](https://www.mheducation.com/highered/product/introduction-computing-systems-bits-gates-c-beyond-patt-patel/M9781260150537.html)
