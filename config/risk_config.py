"""
风控配置模块
提供风险预警规则和阈值配置
"""

import os
from typing import Dict, Any, List, Optional, Union
from enum import Enum
from datetime import datetime, timedelta


class RiskLevel(Enum):
    """风险级别枚举"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RiskType(Enum):
    """风险类型枚举"""
    MISSING_INVOICE = "Missing_Invoice"  # 缺票风险
    TAX_ABNORMAL = "Tax_Abnormal"  # 税负异常
    CASH_FLOW_RISK = "Cash_Flow_Risk"  # 现金流风险
    COMPLIANCE_RISK = "Compliance_Risk"  # 合规风险
    DATA_ANOMALY = "Data_Anomaly"  # 数据异常
    DEADLINE_RISK = "Deadline_Risk"  # 期限风险
    CREDIT_RISK = "Credit_Risk"  # 信用风险


class RiskConfig:
    """风控配置类"""
    
    # 基础配置
    RISK_ALERT_THRESHOLD: float = float(os.getenv("RISK_ALERT_THRESHOLD", "0.8"))  # 风险预警阈值
    RISK_CHECK_INTERVAL: int = int(os.getenv("RISK_CHECK_INTERVAL", "3600"))  # 风险检查间隔(秒)
    RISK_HISTORY_RETENTION_DAYS: int = 90  # 风险历史保留天数
    
    # 风险规则配置
    RISK_RULES: Dict[str, Dict[str, Any]] = {
        # 缺票风险规则
        RiskType.MISSING_INVOICE.value: {
            "name": "缺票风险",
            "description": "检测企业是否存在进项发票缺失情况",
            "thresholds": {
                "missing_ratio": 0.2,  # 缺票比例阈值 20%
                "amount_threshold": 10000,  # 金额阈值 1万元
                "time_threshold": 30,  # 时间阈值 30天
            },
            "conditions": [
                {
                    "type": "ratio",
                    "field": "missing_invoice_ratio",
                    "operator": ">",
                    "value": 0.2,
                    "weight": 0.4
                },
                {
                    "type": "amount",
                    "field": "missing_amount",
                    "operator": ">",
                    "value": 10000,
                    "weight": 0.3
                },
                {
                    "type": "time",
                    "field": "overdue_days",
                    "operator": ">",
                    "value": 30,
                    "weight": 0.3
                }
            ],
            "level_mapping": {
                "low": {"min_score": 0.0, "max_score": 0.3},
                "medium": {"min_score": 0.3, "max_score": 0.6},
                "high": {"min_score": 0.6, "max_score": 0.8},
                "critical": {"min_score": 0.8, "max_score": 1.0}
            }
        },
        
        # 税负异常风险规则
        RiskType.TAX_ABNORMAL.value: {
            "name": "税负异常",
            "description": "检测企业税负率是否异常",
            "thresholds": {
                "tax_burden_deviation": 0.5,  # 税负率偏差阈值 50%
                "industry_comparison": 0.3,  # 行业对比偏差 30%
                "trend_change": 0.4,  # 趋势变化 40%
            },
            "conditions": [
                {
                    "type": "deviation",
                    "field": "tax_burden_ratio",
                    "operator": ">",
                    "value": 0.5,
                    "weight": 0.4
                },
                {
                    "type": "comparison",
                    "field": "industry_tax_burden_diff",
                    "operator": ">",
                    "value": 0.3,
                    "weight": 0.3
                },
                {
                    "type": "trend",
                    "field": "tax_burden_trend_change",
                    "operator": ">",
                    "value": 0.4,
                    "weight": 0.3
                }
            ],
            "level_mapping": {
                "low": {"min_score": 0.0, "max_score": 0.25},
                "medium": {"min_score": 0.25, "max_score": 0.5},
                "high": {"min_score": 0.5, "max_score": 0.75},
                "critical": {"min_score": 0.75, "max_score": 1.0}
            }
        },
        
        # 现金流风险规则
        RiskType.CASH_FLOW_RISK.value: {
            "name": "现金流风险",
            "description": "检测企业现金流是否充足",
            "thresholds": {
                "cash_ratio": 0.2,  # 现金比率阈值 20%
                "current_ratio": 1.0,  # 流动比率阈值 1.0
                "quick_ratio": 0.8,  # 速动比率阈值 0.8
            },
            "conditions": [
                {
                    "type": "ratio",
                    "field": "cash_ratio",
                    "operator": "<",
                    "value": 0.2,
                    "weight": 0.4
                },
                {
                    "type": "ratio",
                    "field": "current_ratio",
                    "operator": "<",
                    "value": 1.0,
                    "weight": 0.3
                },
                {
                    "type": "ratio",
                    "field": "quick_ratio",
                    "operator": "<",
                    "value": 0.8,
                    "weight": 0.3
                }
            ],
            "level_mapping": {
                "low": {"min_score": 0.0, "max_score": 0.3},
                "medium": {"min_score": 0.3, "max_score": 0.6},
                "high": {"min_score": 0.6, "max_score": 0.8},
                "critical": {"min_score": 0.8, "max_score": 1.0}
            }
        },
        
        # 合规风险规则
        RiskType.COMPLIANCE_RISK.value: {
            "name": "合规风险",
            "description": "检测企业是否存在合规问题",
            "thresholds": {
                "late_declaration_days": 15,  # 逾期申报天数
                "incomplete_records": 0.1,  # 记录不完整比例
                "abnormal_transactions": 0.05,  # 异常交易比例
            },
            "conditions": [
                {
                    "type": "time",
                    "field": "late_declaration_days",
                    "operator": ">",
                    "value": 15,
                    "weight": 0.4
                },
                {
                    "type": "ratio",
                    "field": "incomplete_records_ratio",
                    "operator": ">",
                    "value": 0.1,
                    "weight": 0.3
                },
                {
                    "type": "ratio",
                    "field": "abnormal_transactions_ratio",
                    "operator": ">",
                    "value": 0.05,
                    "weight": 0.3
                }
            ],
            "level_mapping": {
                "low": {"min_score": 0.0, "max_score": 0.2},
                "medium": {"min_score": 0.2, "max_score": 0.5},
                "high": {"min_score": 0.5, "max_score": 0.8},
                "critical": {"min_score": 0.8, "max_score": 1.0}
            }
        },
        
        # 数据异常风险规则
        RiskType.DATA_ANOMALY.value: {
            "name": "数据异常",
            "description": "检测数据是否存在异常",
            "thresholds": {
                "data_consistency": 0.95,  # 数据一致性阈值
                "duplicate_ratio": 0.05,  # 重复数据比例
                "missing_ratio": 0.1,  # 缺失数据比例
            },
            "conditions": [
                {
                    "type": "consistency",
                    "field": "data_consistency_score",
                    "operator": "<",
                    "value": 0.95,
                    "weight": 0.4
                },
                {
                    "type": "ratio",
                    "field": "duplicate_data_ratio",
                    "operator": ">",
                    "value": 0.05,
                    "weight": 0.3
                },
                {
                    "type": "ratio",
                    "field": "missing_data_ratio",
                    "operator": ">",
                    "value": 0.1,
                    "weight": 0.3
                }
            ],
            "level_mapping": {
                "low": {"min_score": 0.0, "max_score": 0.25},
                "medium": {"min_score": 0.25, "max_score": 0.5},
                "high": {"min_score": 0.5, "max_score": 0.75},
                "critical": {"min_score": 0.75, "max_score": 1.0}
            }
        },
        
        # 期限风险规则
        RiskType.DEADLINE_RISK.value: {
            "name": "期限风险",
            "description": "检测是否存在申报期限风险",
            "thresholds": {
                "warning_days": 7,  # 预警天数
                "critical_days": 3,  # 严重预警天数
                "overdue_penalty": 0.1,  # 逾期罚款比例
            },
            "conditions": [
                {
                    "type": "time",
                    "field": "days_until_deadline",
                    "operator": "<",
                    "value": 7,
                    "weight": 0.5
                },
                {
                    "type": "time",
                    "field": "days_until_deadline",
                    "operator": "<",
                    "value": 3,
                    "weight": 0.3
                },
                {
                    "type": "ratio",
                    "field": "overdue_penalty_ratio",
                    "operator": ">",
                    "value": 0.1,
                    "weight": 0.2
                }
            ],
            "level_mapping": {
                "low": {"min_score": 0.0, "max_score": 0.3},
                "medium": {"min_score": 0.3, "max_score": 0.6},
                "high": {"min_score": 0.6, "max_score": 0.8},
                "critical": {"min_score": 0.8, "max_score": 1.0}
            }
        }
    }
    
    # 行业基准值
    INDUSTRY_BENCHMARKS: Dict[str, Dict[str, float]] = {
        "制造业": {
            "tax_burden_ratio": 0.05,  # 税负率 5%
            "profit_margin": 0.08,  # 利润率 8%
            "current_ratio": 1.5,  # 流动比率 1.5
            "quick_ratio": 1.0,  # 速动比率 1.0
        },
        "商贸业": {
            "tax_burden_ratio": 0.03,  # 税负率 3%
            "profit_margin": 0.05,  # 利润率 5%
            "current_ratio": 1.2,  # 流动比率 1.2
            "quick_ratio": 0.8,  # 速动比率 0.8
        },
        "服务业": {
            "tax_burden_ratio": 0.04,  # 税负率 4%
            "profit_margin": 0.12,  # 利润率 12%
            "current_ratio": 1.3,  # 流动比率 1.3
            "quick_ratio": 0.9,  # 速动比率 0.9
        },
        "建筑业": {
            "tax_burden_ratio": 0.06,  # 税负率 6%
            "profit_margin": 0.07,  # 利润率 7%
            "current_ratio": 1.4,  # 流动比率 1.4
            "quick_ratio": 0.95,  # 速动比率 0.95
        }
    }
    
    @classmethod
    def get_risk_rule(cls, risk_type: str) -> Optional[Dict[str, Any]]:
        """获取风险规则"""
        return cls.RISK_RULES.get(risk_type)
    
    @classmethod
    def calculate_risk_score(cls, risk_type: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """计算风险评分"""
        rule = cls.get_risk_rule(risk_type)
        if not rule:
            return {"score": 0.0, "level": RiskLevel.LOW.value, "details": []}
        
        total_score = 0.0
        details = []
        
        for condition in rule["conditions"]:
            field = condition["field"]
            operator = condition["operator"]
            threshold = condition["value"]
            weight = condition["weight"]
            
            field_value = data.get(field, 0)
            
            # 根据操作符计算条件得分
            condition_score = 0.0
            if operator == ">":
                condition_score = min(1.0, max(0.0, (field_value - threshold) / threshold))
            elif operator == "<":
                condition_score = min(1.0, max(0.0, (threshold - field_value) / threshold))
            elif operator == "==":
                condition_score = 1.0 if field_value == threshold else 0.0
            elif operator == "!=":
                condition_score = 1.0 if field_value != threshold else 0.0
            
            weighted_score = condition_score * weight
            total_score += weighted_score
            
            details.append({
                "field": field,
                "value": field_value,
                "threshold": threshold,
                "operator": operator,
                "condition_score": condition_score,
                "weight": weight,
                "weighted_score": weighted_score
            })
        
        # 确定风险级别
        level = cls.determine_risk_level(risk_type, total_score)
        
        return {
            "score": total_score,
            "level": level,
            "details": details,
            "rule_name": rule["name"],
            "description": rule["description"]
        }
    
    @classmethod
    def determine_risk_level(cls, risk_type: str, score: float) -> str:
        """确定风险级别"""
        rule = cls.get_risk_rule(risk_type)
        if not rule:
            return RiskLevel.LOW.value
        
        level_mapping = rule["level_mapping"]
        
        for level, range_config in level_mapping.items():
            if range_config["min_score"] <= score < range_config["max_score"]:
                return level
        
        return RiskLevel.CRITICAL.value
    
    @classmethod
    def get_industry_benchmark(cls, industry: str) -> Dict[str, float]:
        """获取行业基准值"""
        return cls.INDUSTRY_BENCHMARKS.get(industry, cls.INDUSTRY_BENCHMARKS["制造业"])
    
    @classmethod
    def compare_with_industry(cls, industry: str, metrics: Dict[str, float]) -> Dict[str, Any]:
        """与行业基准对比"""
        benchmark = cls.get_industry_benchmark(industry)
        comparison = {}
        
        for metric, value in metrics.items():
            benchmark_value = benchmark.get(metric, 0)
            if benchmark_value != 0:
                deviation = (value - benchmark_value) / benchmark_value
                comparison[metric] = {
                    "value": value,
                    "benchmark": benchmark_value,
                    "deviation": deviation,
                    "deviation_percent": deviation * 100
                }
        
        return comparison
    
    @classmethod
    def generate_risk_suggestions(cls, risk_type: str, risk_score: Dict[str, Any]) -> List[str]:
        """生成风险建议"""
        suggestions = []
        score = risk_score["score"]
        level = risk_score["level"]
        
        if risk_type == RiskType.MISSING_INVOICE.value:
            if score > 0.6:
                suggestions.append("立即联系供应商补开进项发票")
                suggestions.append("检查发票管理系统，确保发票及时录入")
                suggestions.append("建立发票预警机制，提前提醒补票")
            elif score > 0.3:
                suggestions.append("定期检查发票完整性")
                suggestions.append("与供应商确认发票开具情况")
        
        elif risk_type == RiskType.TAX_ABNORMAL.value:
            if score > 0.6:
                suggestions.append("立即进行税务筹划，优化税负结构")
                suggestions.append("检查税务申报数据是否准确")
                suggestions.append("咨询专业税务顾问")
            elif score > 0.3:
                suggestions.append("分析税负异常原因")
                suggestions.append("调整经营策略以优化税负")
        
        elif risk_type == RiskType.CASH_FLOW_RISK.value:
            if score > 0.6:
                suggestions.append("立即制定现金流改善计划")
                suggestions.append("加强应收账款管理")
                suggestions.append("寻求短期融资支持")
            elif score > 0.3:
                suggestions.append("优化资金使用效率")
                suggestions.append("建立现金流预警机制")
        
        elif risk_type == RiskType.COMPLIANCE_RISK.value:
            if score > 0.6:
                suggestions.append("立即整改合规问题")
                suggestions.append("完善内部控制制度")
                suggestions.append("加强员工合规培训")
            elif score > 0.3:
                suggestions.append("定期进行合规检查")
                suggestions.append("完善记录管理制度")
        
        return suggestions
    
    @classmethod
    def get_risk_summary(cls, risk_scores: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """获取风险汇总"""
        total_score = 0.0
        high_risk_count = 0
        critical_risk_count = 0
        risk_types = []
        
        for risk_type, score_data in risk_scores.items():
            score = score_data["score"]
            level = score_data["level"]
            
            total_score += score
            
            if level == RiskLevel.HIGH.value:
                high_risk_count += 1
                risk_types.append(risk_type)
            elif level == RiskLevel.CRITICAL.value:
                critical_risk_count += 1
                risk_types.append(risk_type)
        
        # 计算总体风险级别
        avg_score = total_score / len(risk_scores) if risk_scores else 0.0
        overall_level = cls.determine_risk_level("overall", avg_score)
        
        return {
            "overall_score": avg_score,
            "overall_level": overall_level,
            "high_risk_count": high_risk_count,
            "critical_risk_count": critical_risk_count,
            "risk_types": risk_types,
            "total_risks": len(risk_scores)
        }
