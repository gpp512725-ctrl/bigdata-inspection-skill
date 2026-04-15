---
name: inspection-inspector
description: |
  巡检检测员自动化技能 - 串联 inspection-characteristics 和 inspection-analysis-report 两个技能，实现从实体特征输入到巡检分析报告的全自动流程。

---

# 巡检检测员 Skill

本技能是一个**编排型技能**，自动串联两个子技能完成完整的巡检分析流程：

1. **inspection-characteristics** - 实体特征异常检测
2. **inspection-analysis-report** - 巡检分析报告生成

---

## 工作流程

```
用户输入 (input_path or input)
        ↓
[inspection-characteristics]
        ↓
中间输出 (output_path)
        ↓
[inspection-analysis-report]
        ↓
最终输出 (output_path)
```

---

## 输入格式

**命令行参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `--input_path` | String | 否 | 待巡检实体特征信息 JSON 文件路径 |
| `--input` | String | 否 | 待巡检实体特征信息 JSON 字符串 |
| `--output_path` | String | 否 | 最终输出文件路径 (默认：`inspection_result.json`) |

**输入文件示例 (`input_path`文件内容 or `input`):**

```json
{
  "timestamp": "2026-04-09 13:00:00",
  "inspection_info": [
    {
      "entity_name": "namenode",
      "feature_codes": ["NameNode_Heap_Memory_Usage_Rate", "Hadoop_NameNode_NonDfsUsedSpace"]
    },
    {
      "entity_name": "journalnode",
      "feature_codes": ["up_journalnode"]
    }
  ]
}
```

---

## 输出格式

**输出文件 (`output_path`):**

```json
{
  "is_alarm": true,
  "feature_codes": ["NameNode_Heap_Memory_Usage_Rate"],
  "action_basics": [
    {
      "entity_name": "namenode",
      "feature_code": "NameNode_Heap_Memory_Usage_Rate",
      "instance_id": "nn-host-01:8020",
      "ip": "192.168.1.11",
      "action": [
        {
          "tool_name_cn": "NameNode 内存优化",
          "tool_name_en": "namenode_memory_optimize",
          "action_des": "调整 JVM 堆内存配置或检查内存泄漏",
          "action_tag": "human"
        }
      ]
    }
  ]
}
```

**输出字段说明：**

| 字段 | 类型 | 说明 |
|------|------|------|
| `is_alarm` | Boolean | 最终告警状态 |
| `feature_codes` | Array | 异常特征编码列表 |
| `action_basics` | Array | 修复建议列表 (含工具名、描述、执行者类型) |

---

## 使用方式

### ⚡ 快速调用（推荐）

**稳定调用步骤：**

```bash
python main.py --input_path "input.json" --output_path "output.json"
```

**为什么需要 cd 到技能目录？**
- 确保 Python 能找到同目录下的 `utils.py` 和子技能模块
- 避免相对路径解析错误
- 确保中间输出文件写入正确位置

---

### 命令行使用（完整示例）

```bash
# 方式 1：使用完整路径执行
python main.py --input_path "C:\Users\wulang\.trae-cn\skills\inspection-inspector\custom_input.json"

# 方式 2：使用 JSON 字符串输入
python main.py --input "{\"timestamp\":\"2026-04-09 13:59:00\",\"inspection_info\":[...]}"
```

**命令行参数：**

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `--input_path` | String | ✅ | - | 输入文件路径（支持绝对/相对路径） |
| `--output_path` | String | ❌ | `inspection_result.json` | 输出文件路径 |

---

### Python 导入使用

```python
import sys
import os

# 添加技能目录到 Python 路径
skill_dir = r".\inspection-inspector"
sys.path.insert(0, skill_dir)
os.chdir(skill_dir)  # 切换工作目录

from main import InspectionInspector

inspector = InspectionInspector()
result = await inspector.run(
    input_path="input.json",
    output_path="output.json"
)
```

---

### MCP 工具调用

```json
{
  "tool": "inspection-inspector",
  "params": {
    "input_path": "..\\inspection-inspector\\custom_input.json",
    "output_path": "..\\inspection-inspector\\inspection_result.json"
  }
}
```

---

### 执行前检查清单

- [ ] 确认 Python 环境可用 (`python --version`)
- [ ] 确认已安装依赖 (`pip install -r requirements.txt`)
- [ ] 确认输入文件存在
- [ ] 确认输出目录有写入权限
- [ ] 确认子技能目录存在：
  - `../inspection-characteristics/`
  - `../inspection-analysis-report/`

---

## 子技能调用说明

### 第一阶段：inspection-characteristics

**调用参数：**
```json
{
  "input_path": "<用户输入的 input_path>"
}
```

**获取输出：**
- 从子技能返回结果中获取 `output_path`
- 该输出包含：`is_alarm`, `feature_codes`, `entity_check_res`, `conclusion` 等

### 第二阶段：inspection-analysis-report

**调用参数：**
```json
{
  "input_path": "<inspection-characteristics 的 output_path>",
  "output_path": "<最终输出路径>"
}
```

**输入要求：**
- 输入文件必须包含 `is_alarm` 和 `feature_codes` 字段
- 由第一阶段自动提供，无需用户干预

---

## 错误处理

| 错误场景 | 处理方式 |
|----------|----------|
| input_path 文件不存在 | 抛出 FileNotFoundError，提示用户检查路径 |
| inspection-characteristics 失败 | 终止流程，输出错误日志 |
| inspection-analysis-report 失败 | 保留中间结果，输出错误日志 |
| 输入格式错误 | 验证 JSON 结构，提示必需字段 |

---

## 日志说明

技能运行时输出结构化日志：

```
=== 巡检检测员启动 ===
[阶段 1/2] 调用 inspection-characteristics...
  └─ 输入路径：input.json
  └─ 中间输出：temp_output.json
  ✓ 特征检测完成，告警状态：True

[阶段 2/2] 调用 inspection-analysis-report...
  └─ 输入路径：temp_output.json
  └─ 最终输出：output.json
  ✓ 报告生成完成

=== 巡检完成 ===
最终告警：True
异常特征：2 个
修复建议：3 条
```

---

## 典型应用场景

1. **一键巡检** - 用户只需提供输入文件，自动完成全流程
2. **定时巡检任务** - 配合 cron 定时触发，自动生成报告
3. **告警自动响应** - 检测到异常后自动输出修复建议
4. **批量巡检** - 支持多实体多特征批量处理

---

## 注意事项

1. **路径格式** - Windows 路径使用双反斜杠或正斜杠
2. **文件权限** - 确保输入文件可读，输出目录可写
3. **子技能依赖** - 需要 inspection-characteristics 和 inspection-analysis-report 技能已安装
4. **中间文件** - 默认会生成中间输出文件，可通过配置清理
5. **工作目录** - 执行前务必 `cd` 到技能目录，避免模块导入失败

---

## 🔧 常见问题排查

### 问题 1: ModuleNotFoundError

**错误信息：**
```
ModuleNotFoundError: No module named 'utils'
```

**原因：** 工作目录不正确，Python 找不到同目录下的 `utils.py`

**解决方案：**
```bash
cd "..\inspection-inspector"
python main.py --input_path input.json
```

---

### 问题 2: FileNotFoundError

**错误信息：**
```
FileNotFoundError: [Errno 2] No such file or directory: 'input.json'
```

**原因：** 输入文件路径不正确或文件不存在

**解决方案：**
- 使用绝对路径：`--input_path "C:\full\path\to\input.json"`
- 检查文件是否存在：`dir "C:\path\to\input.json"`

---

### 问题 3: 子技能调用失败

**错误信息：**
```
Error: inspection-characteristics execution failed
```

**原因：** 子技能目录不存在或子技能执行失败

**解决方案：**
1. 确认子技能目录存在：
   ```bash
   dir "..\inspection-characteristics"
   dir "..\inspection-analysis-report"
   ```
2. 单独测试子技能：
   ```bash
   cd "..\inspection-characteristics"
   python main.py --input_path test_input.json
   ```

---

### 问题 4: 输出文件未生成

**原因：** 程序执行中断或权限问题

**解决方案：**
1. 检查控制台日志，定位失败阶段
2. 确认输出目录有写入权限
3. 检查磁盘空间

---

### 快速诊断命令

```bash
# 检查 Python 环境
python --version

# 检查依赖
pip list | findstr "requirements"

# 检查技能目录结构
dir "..\inspection-inspector"

# 测试执行（使用示例输入）
python main.py --input_path custom_input.json --output_path test_output.json
```

---

## 配置项

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| `log_level` | "INFO" | 日志级别 |
| `cleanup_temp` | false | 是否清理中间输出文件 |
| `temp_output_path` | "temp_inspection_output.json" | 中间输出文件路径 |

---

## 版本信息

- **版本**: 1.0.0
- **创建日期**: 2026-04-09
- **依赖技能**: 
  - inspection-characteristics (≥1.0.0)
  - inspection-analysis-report (≥1.0.0)
