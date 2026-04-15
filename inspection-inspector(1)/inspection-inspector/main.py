#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
巡检检测员 - 自动化巡检分析流程编排技能

串联 inspection-characteristics 和 inspection-analysis-report 两个技能，
实现从实体特征输入到巡检分析报告的全自动流程。
"""

import argparse
import json
import logging
import os
import sys
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('inspection-inspector')

# 获取技能目录路径
SKILLS_DIR = Path(__file__).parent.parent
INSPECTION_CHAR_DIR = SKILLS_DIR / "inspection-characteristics"
INSPECTION_REPORT_DIR = SKILLS_DIR / "inspection-analysis-report"


class InspectionInspector:
    """巡检检测员编排器"""
    
    def __init__(self, log_level: str = 'INFO', cleanup_temp: bool = False):
        """
        初始化编排器
        
        Args:
            log_level: 日志级别
            cleanup_temp: 是否清理中间输出文件
        """
        logger.setLevel(getattr(logging, log_level.upper()))
        self.cleanup_temp = cleanup_temp
        self.temp_output_path = "temp_inspection_output.json"
        self.temp_dir = Path(__file__).parent / "temp"
        self.temp_dir.mkdir(exist_ok=True)
    
    async def run(
        self,
        input_path: str,
        output_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        执行完整巡检流程
        
        Args:
            input_path: 待巡检实体特征信息 JSON 文件路径
            output_path: 最终输出文件路径 (默认：inspection_result.json)
            
        Returns:
            最终巡检分析结果
        """
        if output_path is None:
            output_path = "inspection_result.json"
        
        logger.info("=== 巡检检测员启动 ===")
        
        # 验证输入文件
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"输入文件不存在：{input_path}")
        
        # ========== 阶段 1: 调用 inspection-characteristics ==========
        logger.info("[阶段 1/2] 调用 inspection-characteristics...")
        logger.info(f"  └─ 输入路径：{input_path}")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # 定义中间文件路径
        inspection_characteristics_output = self.temp_dir / f"inspection_characteristics_{timestamp}.json"
        inspection_analysis_report_output = self.temp_dir / f"inspection_analysis_report_{timestamp}.json"
        
        try:
            # 使用 subprocess 调用 inspection-characteristics 技能
            char_script = INSPECTION_CHAR_DIR / "main.py"
            # char_output = self.temp_output_path
            
            # inspection-characteristics 使用 --input_path 和 --output_path 参数
            result = subprocess.run(
                [sys.executable, str(char_script), "--input_path", input_path, "--output_path", inspection_characteristics_output],
                # capture_output=True,
                text=True,
                encoding="utf-8",
                cwd=str(INSPECTION_CHAR_DIR),
                timeout=300
            )

            
            if result.returncode != 0:
                raise RuntimeError(f"inspection-characteristics 执行失败：{result.stderr}")
            
            # 读取中间结果
            step1_output_path = inspection_characteristics_output
            with open(step1_output_path, 'r', encoding='utf-8') as f:
                char_result = json.load(f)
            
            is_alarm = char_result.get('is_alarm', False)
            logger.info(f"  └─ 中间输出：{step1_output_path}")
            logger.info(f"  ✓ 特征检测完成，告警状态：{is_alarm}")
            
        except Exception as e:
            logger.error(f"  ✗ inspection-characteristics 失败：{e}")
            raise
        
        # ========== 阶段 2: 调用 inspection-analysis-report ==========
        logger.info("[阶段 2/2] 调用 inspection-analysis-report...")
        logger.info(f"  └─ 输入路径：{step1_output_path}")
        logger.info(f"  └─ 最终输出：{output_path}")
        
        try:
            # 使用 subprocess 调用 inspection-analysis-report 技能
            report_script = INSPECTION_REPORT_DIR / "main.py"
            
            # inspection-analysis-report 使用 --input_path 和 --output_path 参数
            result = subprocess.run(
                [sys.executable, str(report_script), "--input", step1_output_path, "--output", inspection_analysis_report_output],
                # capture_output=True,
                text=True,
                encoding="utf-8",
                cwd=str(INSPECTION_REPORT_DIR),
                timeout=300
            )
            
            if result.returncode != 0:
                raise RuntimeError(f"inspection-analysis-report 执行失败：{result.stderr}")
            
            # 读取step2的结果
            step2_output_path = inspection_analysis_report_output
            with open(step2_output_path, 'r', encoding='utf-8') as f:
                final_result = json.load(f)
                
             # 输出结果到文件
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(final_result, f, indent=2, ensure_ascii=False)
            
            logger.info(f"  ✓ 报告生成完成")
            
        except Exception as e:
            logger.error(f"  ✗ inspection-analysis-report 失败：{e}")
            raise
        
        # ========== 清理中间文件 (可选) ==========
        if self.cleanup_temp and os.path.exists(self.temp_dir):
            os.remove(self.temp_dir)
            logger.info(f"  ✓ 已清理中间文件：{self.temp_dir}")
        
        # ========== 输出摘要 ==========
        logger.info("=== 巡检完成 ===")
        logger.info(f"最终告警：{final_result.get('is_alarm', False)}")
        logger.info(f"异常特征：{len(final_result.get('feature_codes', []))} 个")
        logger.info(f"修复建议：{len(final_result.get('action_basics', []))} 条")
        
        return final_result


def main():
    """命令行入口"""
    parser = argparse.ArgumentParser(
        description='巡检检测员 - 自动化巡检分析流程编排',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  python main.py --input_path input.json --output_path output.json
  python main.py --input_path input.json
        '''
    )
    
    parser.add_argument(
        '--input_path',
        type=str,
        # required=True,
        help='待巡检实体特征信息 JSON 文件路径',
        default="custom_input.json"
    )
    
    parser.add_argument(
        "--input", type=str, help="自定义输入数据 (JSON 字符串)"
    )
    
    parser.add_argument(
        '--output_path',
        type=str,
        default='inspection_result.json',
        help='最终输出文件路径 (默认：inspection_result.json)'
    )
    
    parser.add_argument(
        '--log-level',
        type=str,
        default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        help='日志级别 (默认：INFO)'
    )
    
    parser.add_argument(
        '--cleanup-temp',
        action='store_true',
        help='是否清理中间输出文件'
    )
    
    args = parser.parse_args()
    
    # 创建编排器并执行
    inspector = InspectionInspector(
        log_level=args.log_level,
        cleanup_temp=args.cleanup_temp
    )
    
    if not args.input_path and args.input:
        with open("user_input.json", "w", encoding="utf-8") as f:
            input = json.loads(args.input)
            json.dump(input, f, ensure_ascii=False, indent=2)
        args.input_path="user_input.json"
    
    try:
        import asyncio
        result = asyncio.run(inspector.run(
            input_path=args.input_path,
            output_path=args.output_path
        ))
        
        # 输出最终结果到控制台
        logger.info("\n=== 最终输出 ===")
        logger.info(json.dumps(result, ensure_ascii=False, indent=2))
        
    except Exception as e:
        logger.error(f"巡检失败：{e}")
        raise Exception("运行失败")

    return result


if __name__ == '__main__':
    main()
