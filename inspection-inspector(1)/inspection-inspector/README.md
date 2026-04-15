# 巡检检测员 Skill

自动化巡检分析流程编排技能 - 串联 `inspection-characteristics` 和 `inspection-analysis-report`。

## 快速开始

```bash
python main.py --input_path input.json --output_path output.json
```

## 目录结构

```
inspection-inspector/
├── SKILL.md          # 技能文档 (OpenClaw 识别用)
├── README.md         # 使用说明
├── main.py           # 主程序
├── scripts/          # 脚本目录 (可选)
└── references/       # 参考资源 (可选)
```

## 依赖技能

- `inspection-characteristics` - 实体特征异常检测
- `inspection-analysis-report` - 巡检分析报告生成

## 输入示例

```json
{
  "timestamp": "2026-04-09 13:00:00",
  "inspection_info": [
    {
      "entity_name": "namenode",
      "feature_codes": ["NameNode_Heap_Memory_Usage_Rate"]
    }
  ]
}
```

## 输出示例

```json
{
  "is_alarm": true,
  "feature_codes": ["NameNode_Heap_Memory_Usage_Rate"],
  "action_basics": [...]
}
```

## 版本

1.0.0 (2026-04-09)
