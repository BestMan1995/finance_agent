"""
税务配置模块
提供税种计算规则和税率配置
"""

import os
from typing import Dict, Any, List, Optional
from datetime import datetime, date
from enum import Enum


class TaxType(Enum):
    """税种类型枚举"""
    VAT = "VAT"  # 增值税
    CORPORATE_INCOME_TAX = "Corporate_Income_Tax"  # 企业所得税
    PERSONAL_INCOME_TAX = "Personal_Income_Tax"  # 个人所得税
    STAMP_DUTY = "Stamp_Duty"  # 印花税
    URBAN_MAINTENANCE_TAX = "Urban_Maintenance_Tax"  # 城市维护建设税
    EDUCATION_SURCHARGE = "Education_Surcharge"  # 教育费附加
    LOCAL_EDUCATION_SURCHARGE = "Local_Education_Surcharge"  # 地方教育附加


class TaxPayerType(Enum):
    """纳税人类型枚举"""
    GENERAL_TAXPAYER = "一般纳税人"  # 一般纳税人
    SMALL_SCALE_TAXPAYER = "小规模纳税人"  # 小规模纳税人


class TaxConfig:
    """税务配置类"""
    
    # 基础税率配置
    TAX_RATES: Dict[str, float] = {
        # 增值税税率
        "vat_standard": float(os.getenv("TAX_RATE_VAT", "0.13")),  # 标准税率 13%
        "vat_low": 0.09,  # 低税率 9%
        "vat_minimum": 0.06,  # 征收率 6%
        "vat_small_scale": 0.03,  # 小规模征收率 3%
        "vat_small_scale_preferential": 0.01,  # 小规模优惠征收率 1%
        
        # 企业所得税税率
        "corporate_standard": float(os.getenv("TAX_RATE_CORPORATE", "0.25")),  # 标准税率 25%
        "corporate_small_micro": 0.20,  # 小型微利企业 20%
        "corporate_high_tech": 0.15,  # 高新技术企业 15%
        "corporate_preferential": 0.10,  # 优惠税率 10%
        
        # 个人所得税税率
        "personal_threshold": float(os.getenv("TAX_RATE_PERSONAL_THRESHOLD", "50000")),  # 起征点 50000元/年
        
        # 印花税税率
        "stamp_duty_contract": 0.0003,  # 合同 0.03%
        "stamp_duty_property": 0.0005,  # 产权转移书据 0.05%
        "stamp_duty_account_book": 0.0025,  # 营业账簿 0.025%
        
        # 附加税费税率
        "urban_maintenance_tax": 0.07,  # 城市维护建设税 7%
        "education_surcharge": 0.03,  # 教育费附加 3%
        "local_education_surcharge": 0.02,  # 地方教育附加 2%
    }
    
    # 税收优惠政策
    TAX_PREFERENCES: Dict[str, Dict[str, Any]] = {
        "small_scale_monthly": {
            "threshold": 100000,  # 月销售额10万元以下
            "rate": 0.0,  # 免征增值税
            "description": "小规模纳税人月销售额10万元以下免征增值税"
        },
        "small_scale_quarterly": {
            "threshold": 300000,  # 季销售额30万元以下
            "rate": 0.0,  # 免征增值税
            "description": "小规模纳税人季销售额30万元以下免征增值税"
        },
        "corporate_small_micro": {
            "annual_profit_threshold": 1000000,  # 年应纳税所得额100万元以下
            "rate": 0.025,  # 实际税负2.5%
            "description": "小型微利企业所得税优惠"
        },
        "corporate_small_micro_tier2": {
            "annual_profit_threshold": 3000000,  # 年应纳税所得额100-300万元
            "rate": 0.05,  # 实际税负5%
            "description": "小型微利企业所得税优惠第二档"
        }
    }
    
    # 个人所得税累进税率表
    PERSONAL_INCOME_TAX_BRACKETS: List[Dict[str, Any]] = [
        {"min": 0, "max": 36000, "rate": 0.03, "deduction": 0},  # 3%
        {"min": 36000, "max": 144000, "rate": 0.10, "deduction": 2520},  # 10%
        {"min": 144000, "max": 300000, "rate": 0.20, "deduction": 16920},  # 20%
        {"min": 300000, "max": 420000, "rate": 0.25, "deduction": 31920},  # 25%
        {"min": 420000, "max": 660000, "rate": 0.30, "deduction": 52920},  # 30%
        {"min": 660000, "max": 960000, "rate": 0.35, "deduction": 85920},  # 35%
        {"min": 960000, "max": float('inf'), "rate": 0.45, "deduction": 181920},  # 45%
    ]
    
    # 专项扣除标准
    SPECIAL_DEDUCTIONS: Dict[str, float] = {
        "children_education": 1000,  # 子女教育 1000元/月
        "continuing_education": 400,  # 继续教育 400元/月
        "medical_treatment": 2000,  # 大病医疗 2000元/月
        "housing_loan": 1000,  # 住房贷款利息 1000元/月
        "housing_rent": 800,  # 住房租金 800-1500元/月
        "elderly_care": 2000,  # 赡养老人 2000元/月
    }
    
    # 税务计算公式
    CALCULATION_FORMULAS: Dict[str, str] = {
        "vat_general": "tax_amount = (sales_amount - purchase_amount) * tax_rate",
        "vat_small_scale": "tax_amount = sales_amount * tax_rate",
        "corporate_income_tax": "tax_amount = taxable_income * tax_rate",
        "personal_income_tax": "tax_amount = (taxable_income - deductions - special_deductions - standard_deduction) * tax_rate - quick_deduction",
        "stamp_duty": "tax_amount = contract_amount * tax_rate",
        "urban_maintenance_tax": "tax_amount = vat_amount * tax_rate",
        "education_surcharge": "tax_amount = vat_amount * tax_rate",
    }
    
    @classmethod
    def get_tax_rate(cls, tax_type: str, taxpayer_type: str = None, **kwargs) -> float:
        """获取税率"""
        if tax_type == TaxType.VAT.value:
            if taxpayer_type == TaxPayerType.SMALL_SCALE_TAXPAYER.value:
                # 小规模纳税人
                annual_sales = kwargs.get("annual_sales", 0)
                if annual_sales <= 1200000:  # 年销售额120万元以下
                    return cls.TAX_RATES["vat_small_scale_preferential"]
                else:
                    return cls.TAX_RATES["vat_small_scale"]
            else:
                # 一般纳税人
                return cls.TAX_RATES["vat_standard"]
        
        elif tax_type == TaxType.CORPORATE_INCOME_TAX.value:
            enterprise_type = kwargs.get("enterprise_type", "standard")
            if enterprise_type == "small_micro":
                return cls.TAX_RATES["corporate_small_micro"]
            elif enterprise_type == "high_tech":
                return cls.TAX_RATES["corporate_high_tech"]
            else:
                return cls.TAX_RATES["corporate_standard"]
        
        else:
            return cls.TAX_RATES.get(tax_type, 0.0)
    
    @classmethod
    def get_tax_preference(cls, tax_type: str, **kwargs) -> Optional[Dict[str, Any]]:
        """获取税收优惠政策"""
        if tax_type == TaxType.VAT.value:
            sales_amount = kwargs.get("sales_amount", 0)
            period = kwargs.get("period", "monthly")
            
            if period == "monthly":
                preference = cls.TAX_PREFERENCES["small_scale_monthly"]
                if sales_amount <= preference["threshold"]:
                    return preference
            elif period == "quarterly":
                preference = cls.TAX_PREFERENCES["small_scale_quarterly"]
                if sales_amount <= preference["threshold"]:
                    return preference
        
        elif tax_type == TaxType.CORPORATE_INCOME_TAX.value:
            annual_profit = kwargs.get("annual_profit", 0)
            
            if annual_profit <= cls.TAX_PREFERENCES["corporate_small_micro"]["annual_profit_threshold"]:
                return cls.TAX_PREFERENCES["corporate_small_micro"]
            elif annual_profit <= cls.TAX_PREFERENCES["corporate_small_micro_tier2"]["annual_profit_threshold"]:
                return cls.TAX_PREFERENCES["corporate_small_micro_tier2"]
        
        return None
    
    @classmethod
    def calculate_personal_income_tax(cls, annual_income: float, deductions: Dict[str, float] = None) -> Dict[str, Any]:
        """计算个人所得税"""
        if deductions is None:
            deductions = {}
        
        # 计算应纳税所得额
        standard_deduction = cls.TAX_RATES["personal_threshold"]
        special_deduction = sum(deductions.values())
        taxable_income = max(0, annual_income - standard_deduction - special_deduction)
        
        # 计算应纳税额
        tax_amount = 0.0
        tax_rate = 0.0
        quick_deduction = 0.0
        
        for bracket in cls.PERSONAL_INCOME_TAX_BRACKETS:
            if taxable_income > bracket["min"]:
                if taxable_income <= bracket["max"]:
                    tax_rate = bracket["rate"]
                    quick_deduction = bracket["deduction"]
                    tax_amount = taxable_income * tax_rate - quick_deduction
                    break
                else:
                    tax_rate = bracket["rate"]
                    quick_deduction = bracket["deduction"]
        
        return {
            "annual_income": annual_income,
            "standard_deduction": standard_deduction,
            "special_deduction": special_deduction,
            "taxable_income": taxable_income,
            "tax_rate": tax_rate,
            "quick_deduction": quick_deduction,
            "tax_amount": max(0, tax_amount),
            "monthly_tax_amount": max(0, tax_amount) / 12
        }
    
    @classmethod
    def calculate_vat(cls, sales_amount: float, purchase_amount: float = 0, 
                     taxpayer_type: str = TaxPayerType.GENERAL_TAXPAYER.value, 
                     period: str = "monthly", annual_sales: float = None) -> Dict[str, Any]:
        """计算增值税"""
        if annual_sales is None:
            annual_sales = sales_amount * (12 if period == "monthly" else 4)
        
        # 检查优惠政策
        preference = cls.get_tax_preference(TaxType.VAT.value, 
                                           sales_amount=sales_amount, 
                                           period=period, 
                                           annual_sales=annual_sales)
        
        if preference:
            tax_rate = preference["rate"]
            tax_amount = 0
        else:
            tax_rate = cls.get_tax_rate(TaxType.VAT.value, taxpayer_type, annual_sales=annual_sales)
            
            if taxpayer_type == TaxPayerType.SMALL_SCALE_TAXPAYER.value:
                # 小规模纳税人
                tax_amount = sales_amount * tax_rate
            else:
                # 一般纳税人
                tax_amount = (sales_amount - purchase_amount) * tax_rate
        
        # 计算附加税费
        urban_maintenance_tax = tax_amount * cls.TAX_RATES["urban_maintenance_tax"]
        education_surcharge = tax_amount * cls.TAX_RATES["education_surcharge"]
        local_education_surcharge = tax_amount * cls.TAX_RATES["local_education_surcharge"]
        
        total_tax = tax_amount + urban_maintenance_tax + education_surcharge + local_education_surcharge
        
        return {
            "sales_amount": sales_amount,
            "purchase_amount": purchase_amount,
            "taxpayer_type": taxpayer_type,
            "tax_rate": tax_rate,
            "vat_amount": tax_amount,
            "urban_maintenance_tax": urban_maintenance_tax,
            "education_surcharge": education_surcharge,
            "local_education_surcharge": local_education_surcharge,
            "total_tax": total_tax,
            "preference": preference
        }
    
    @classmethod
    def get_tax_calendar(cls, year: int = None) -> List[Dict[str, Any]]:
        """获取税务日历"""
        if year is None:
            year = datetime.now().year
        
        calendar = []
        
        # 月度申报
        for month in range(1, 13):
            calendar.append({
                "date": f"{year}-{month:02d}-15",
                "type": "monthly_declaration",
                "description": f"{month}月度税务申报",
                "tax_types": [TaxType.VAT.value, TaxType.PERSONAL_INCOME_TAX.value]
            })
        
        # 季度申报
        for quarter in range(1, 5):
            month = quarter * 3
            calendar.append({
                "date": f"{year}-{month:02d}-15",
                "type": "quarterly_declaration",
                "description": f"第{quarter}季度税务申报",
                "tax_types": [TaxType.CORPORATE_INCOME_TAX.value]
            })
        
        # 年度申报
        calendar.append({
            "date": f"{year}-05-31",
            "type": "annual_declaration",
            "description": "企业所得税年度汇算清缴",
            "tax_types": [TaxType.CORPORATE_INCOME_TAX.value]
        })
        
        return calendar
    
    @classmethod
    def validate_tax_calculation(cls, tax_type: str, calculation_data: Dict[str, Any]) -> Dict[str, Any]:
        """验证税务计算结果"""
        validation_result = {
            "valid": True,
            "errors": [],
            "warnings": []
        }
        
        if tax_type == TaxType.VAT.value:
            sales_amount = calculation_data.get("sales_amount", 0)
            purchase_amount = calculation_data.get("purchase_amount", 0)
            
            if sales_amount < 0:
                validation_result["valid"] = False
                validation_result["errors"].append("销售额不能为负数")
            
            if purchase_amount < 0:
                validation_result["valid"] = False
                validation_result["errors"].append("购进额不能为负数")
            
            if purchase_amount > sales_amount:
                validation_result["warnings"].append("购进额大于销售额，请检查数据")
        
        elif tax_type == TaxType.CORPORATE_INCOME_TAX.value:
            taxable_income = calculation_data.get("taxable_income", 0)
            
            if taxable_income < 0:
                validation_result["warnings"].append("应纳税所得额为负数，可结转以后年度")
        
        return validation_result
