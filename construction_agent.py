# -*- coding: utf-8 -*-
"""
施工指令Agent - 完整版
功能: 根据施工对象类型检索PCP规程，生成结构化施工指令
新增: 施工环境信息（架空/地下/管道/室内）
"""
import json
import os
from typing import List, Dict, Optional
from export_templates import export_construction_to_csv, export_construction_to_json

DATA_DIR = os.path.join(os.path.dirname(__file__), 'mock_data')

# 施工环境类型
ENV_AERIAL = '架空'
ENV_UNDERGROUND = '地下'
ENV_CONDUIT = '管道'
ENV_INDOOR = '室内'

# 施工对象类型 → PCP规程章节映射
PCP_KNOWLEDGE = {
    'PBO': {
        'name': 'Pole Mounted Distribution Box (PBO)',
        'sections': {
            'materials': 'PBO箱体(含配件)、光缆固定件、防水接头、标签',
            'preconditions': [
                '1. 现场安全交底已完成',
                '2. 电杆基础已验收合格',
                '3. 物料已运抵现场并核对',
                '4. 施工区域已设置警示标志'
            ],
            'steps': [
                {'step': 1, 'action': '安装电杆抱箍支架', 'detail': '在电杆上安装7m/9m抱箍，紧固螺栓力矩符合要求'},
                {'step': 2, 'action': '固定PBO箱体', 'detail': '将PBO箱体安装到支架上，水平度≤2mm/m'},
                {'step': 3, 'action': '引入光缆', 'detail': '从杆下引入光缆，弯曲半径≥光缆外径20倍'},
                {'step': 4, 'action': '光纤熔接', 'detail': '按色谱顺序熔接，每芯损耗≤0.3dB'},
                {'step': 5, 'action': '盘纤与封箱', 'detail': '盘纤整齐，弯曲半径≥30mm，箱体密封'},
                {'step': 6, 'action': '标签粘贴', 'detail': '箱体标签+光缆标签，含QR码'},
                {'step': 7, 'action': '测试验证', 'detail': 'OTDR测试、光功率测试'}
            ],
            'quality_requirements': [
                '1. 箱体安装高度≥2.5m(从地面到箱体底部)',
                '2. 箱体垂直度偏差≤2mm/m',
                '3. 光缆弯曲半径≥光缆外径20倍',
                '4. 熔接接头损耗≤0.3dB/芯',
                '5. 箱体密封防水等级IP65'
            ],
            'safety_requirements': [
                '1. 施工人员必须佩戴安全帽、安全带',
                '2. 高空作业必须使用双钩安全带',
                '3. 作业区域设置警示标志和围栏',
                '4. 恶劣天气(雷雨/大风)禁止高空作业',
                '5. 电力线路附近施工需保持安全距离'
            ],
            'test_requirements': [
                {'test': '光功率测试', 'standard': '接收光功率≥-28dBm'},
                {'test': 'OTDR测试', 'standard': '全程损耗≤设计值+0.5dB'},
                {'test': '端到端通断测试', 'standard': '100%纤芯通断正常'}
            ],
            'acceptance_criteria': [
                '1. 所有测试项目通过',
                '2. 标签完整、清晰、粘贴牢固',
                '3. 箱体安装牢固、无晃动',
                '4. 施工记录完整、可追溯'
            ]
        }
    },
    'BPE': {
        'name': 'Building Entrance Point (BPE) - 地下室/通道安装',
        'sections': {
            'materials': 'BPE箱体、光缆固定件、防水接头、标签、接地线',
            'preconditions': [
                '1. 现场安全交底已完成',
                '2. 通道/地下室环境已清理',
                '3. 物料已运抵现场并核对'
            ],
            'steps': [
                {'step': 1, 'action': '安装BPE箱体支架', 'detail': '在通道壁安装支架，膨胀螺栓固定'},
                {'step': 2, 'action': '固定BPE箱体', 'detail': '将BPE箱体安装到支架上，水平度≤2mm/m'},
                {'step': 3, 'action': '引入光缆', 'detail': '从管道引入光缆，弯曲半径符合要求'},
                {'step': 4, 'action': '光纤熔接', 'detail': '按色谱顺序熔接，每芯损耗≤0.3dB'},
                {'step': 5, 'action': '盘纤与封箱', 'detail': '盘纤整齐，弯曲半径≥30mm，箱体密封'},
                {'step': 6, 'action': '标签粘贴', 'detail': '箱体标签含QR码'},
                {'step': 7, 'action': '测试验证', 'detail': 'OTDR测试、光功率测试'}
            ],
            'quality_requirements': [
                '1. 箱体安装高度≥1.5m(从地面到箱体底部)',
                '2. 箱体垂直度偏差≤2mm/m',
                '3. 光缆弯曲半径≥光缆外径20倍',
                '4. 熔接接头损耗≤0.3dB/芯',
                '5. 箱体密封防水等级IP65',
                '6. 接地电阻≤10Ω'
            ],
            'safety_requirements': [
                '1. 施工人员必须佩戴安全帽、防护手套',
                '2. 井道/通道作业需保持通风',
                '3. 照明不足时需使用防爆照明'
            ],
            'test_requirements': [
                {'test': '光功率测试', 'standard': '接收光功率≥-28dBm'},
                {'test': 'OTDR测试', 'standard': '全程损耗≤设计值+0.5dB'},
                {'test': '接地电阻测试', 'standard': '≤10Ω'}
            ],
            'acceptance_criteria': [
                '1. 所有测试项目通过',
                '2. 标签完整、清晰',
                '3. 箱体安装牢固',
                '4. 施工记录完整'
            ]
        }
    },
    'CABLE': {
        'name': '光缆敷设(架空/管道)',
        'sections': {
            'materials': '光缆、钢绞线(6mm)、挂钩、电缆挂板、防震锤',
            'preconditions': [
                '1. 路由勘察已完成',
                '2. 电杆/管道已验收',
                '3. 光缆盘运抵现场'
            ],
            'steps': [
                {'step': 1, 'action': '架设钢绞线', 'detail': '安装钢绞线，张力符合设计要求'},
                {'step': 2, 'action': '光缆敷设', 'detail': '用滑轮牵引光缆，牵引力≤光缆允许张力80%'},
                {'step': 3, 'action': '光缆固定', 'detail': '用挂钩固定光缆，挂钩间距≤50cm'},
                {'step': 4, 'action': '光缆余长盘留', 'detail': '每杆盘留余长≥5m，弯曲半径≥20倍外径'},
                {'step': 5, 'action': '标签粘贴', 'detail': '每杆贴光缆标签'}
            ],
            'quality_requirements': [
                '1. 光缆垂度符合设计要求',
                '2. 挂钩间距≤50cm',
                '3. 光缆弯曲半径≥20倍外径',
                '4. 光缆接头盒安装牢固、防水'
            ],
            'safety_requirements': [
                '1. 施工人员必须佩戴安全帽、安全带',
                '2. 跨越道路需设置警示标志',
                '3. 与电力线交叉需保持安全距离'
            ],
            'test_requirements': [
                {'test': 'OTDR全程测试', 'standard': '损耗≤设计值'},
                {'test': '光功率测试', 'standard': '接收光功率≥设计值-1dB'}
            ],
            'acceptance_criteria': [
                '1. 光缆敷设路由符合设计',
                '2. 标签完整',
                '3. 测试全部通过'
            ]
        }
    }
}

# 施工环境 → 额外要求映射
ENV_REQUIREMENTS = {
    ENV_AERIAL: {
        'extra_safety': ['高空作业许可证', '防坠落装置', '天气监测(风力<6级)'],
        'extra_quality': ['杆上固定件防腐处理', '光缆垂度偏差≤10cm'],
        'extra_tools': ['安全带', '滑轮组', '紧线器']
    },
    ENV_UNDERGROUND: {
        'extra_safety': ['通风设备', '气体检测仪', '防爆照明'],
        'extra_quality': ['防水处理', '接地电阻≤10Ω'],
        'extra_tools': ['通风机', '抽水泵', '防爆灯']
    },
    ENV_CONDUIT: {
        'extra_safety': ['管道通风', '防坠落措施'],
        'extra_quality': ['管道清理', '子管分配'],
        'extra_tools': ['穿管器', '润滑剂', '管道清洗机']
    },
    ENV_INDOOR: {
        'extra_safety': ['防火措施', '粉尘防护'],
        'extra_quality': ['墙面修复', '防火封堵'],
        'extra_tools': ['电钻', '膨胀螺栓', '防火泥']
    }
}


def detect_environment(obj: Dict) -> str:
    """根据对象属性自动检测施工环境
    
    Args:
        obj: 工程对象字典
        
    Returns:
        施工环境类型: 架空/地下/管道/室内
    """
    mode = obj.get('mode_pose', '').upper()
    obj_type = obj.get('type', '')
    
    if mode in ('AERIEN', 'POLE'):
        return ENV_AERIAL
    elif mode in ('CHAMBRE', 'SOUTERRAIN'):
        return ENV_UNDERGROUND
    elif mode in ('CONDUIT', 'FAÇADE'):
        return ENV_CONDUIT
    elif mode in ('INTERIEUR', 'MUR'):
        return ENV_INDOOR
    else:
        # 根据对象类型推断
        if obj_type == 'PBO':
            return ENV_AERIAL
        elif obj_type == 'BPE':
            return ENV_UNDERGROUND
        else:
            return ENV_AERIAL  # 默认架空


class ConstructionInstruction:
    def __init__(self, object_type: str, object_code: str, location: str,
                 environment: str, bom_materials: List[Dict], fiber_results: List[Dict]):
        self.object_type = object_type
        self.object_code = object_code
        self.location = location
        self.environment = environment
        self.bom_materials = bom_materials
        self.fiber_results = fiber_results

    def generate(self) -> Dict:
        """根据施工对象类型和环境生成施工指令"""
        pcp = PCP_KNOWLEDGE.get(self.object_type, None)
        if not pcp:
            return self._unknown_template()

        sec = pcp['sections']
        env_req = ENV_REQUIREMENTS.get(self.environment, {})
        
        # 合并环境额外要求
        safety = sec['safety_requirements'] + [f'[{self.environment}] {s}' for s in env_req.get('extra_safety', [])]
        quality = sec['quality_requirements'] + [f'[{self.environment}] {q}' for q in env_req.get('extra_quality', [])]

        return {
            '施工对象': {
                '对象类型': pcp['name'],
                '对象编码': self.object_code,
                '施工地点': self.location,
                '施工环境': self.environment
            },
            '所需材料': self._format_materials(),
            '前置条件': sec['preconditions'],
            '施工步骤': sec['steps'],
            '工艺要求': quality,
            '安全要求': safety,
            '测试要求': [f"{t['test']}: {t['standard']}" for t in sec['test_requirements']],
            '质量检查点': [
                '1. 材料进场验收',
                '2. 施工过程旁站检查',
                '3. 隐蔽工程验收',
                '4. 完工测试验收'
            ],
            '验收标准': sec['acceptance_criteria'],
            '规程引用': {
                '规程名称': 'Operational Procedure 07.02 - PCP Installation',
                '章节': f'Section {self._get_section_number()}',
                '版本': 'Rev 1.0'
            },
            '环境附加要求': {
                '额外工具': env_req.get('extra_tools', []),
                '环境类型': self.environment
            }
        }

    def _format_materials(self) -> List[Dict]:
        """从BOM结果中筛选与本施工对象相关的物料"""
        related = [m for m in self.bom_materials
                   if self.object_code in str(m.get('对应设计对象', ''))]
        if not related:
            pcp = PCP_KNOWLEDGE.get(self.object_type, {})
            mats = pcp.get('sections', {}).get('materials', '')
            return [{'物料名称': mats, '数量': '详见BOM表', '备注': 'PCP规程默认材料'}]
        return related

    def _get_section_number(self) -> str:
        mapping = {'PBO': '3.2', 'BPE': '3.3', 'CABLE': '4.1'}
        return mapping.get(self.object_type, 'x.x')

    def _unknown_template(self) -> Dict:
        return {
            '施工对象': {'对象类型': f'未知类型({self.object_type})', '对象编码': self.object_code,
                        '施工环境': self.environment},
            '所需材料': [{'说明': '无法匹配PCP规程，请人工确认'}],
            '前置条件': ['待确认'],
            '施工步骤': [{'step': 1, 'action': '待确认', 'detail': '该施工对象类型无对应PCP规程'}],
            '工艺要求': ['待确认'],
            '安全要求': ['待确认'],
            '测试要求': ['待确认'],
            '质量检查点': ['待确认'],
            '验收标准': ['待确认'],
            '规程引用': {'规程名称': '无匹配规程'},
            '环境附加要求': {'额外工具': [], '环境类型': self.environment}
        }


class ConstructionAgent:
    """施工指令生成Agent"""

    def __init__(self, bom_path: str = None, fiber_path: str = None):
        self.bom_path = bom_path or os.path.join(DATA_DIR, '..', 'output', 'bom_output.json')
        self.fiber_path = fiber_path or os.path.join(DATA_DIR, '..', 'output', 'fiber_output.json')
        self.bom_data = self._load_json(self.bom_path)
        self.fiber_data = self._load_json(self.fiber_path)
        self.instructions = []

    def _load_json(self, path: str) -> dict:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}

    def _load_engineering_data(self) -> dict:
        path = os.path.join(DATA_DIR, 'engineering_objects.json')
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def generate_all(self) -> List[Dict]:
        self.instructions = []
        eng = self._load_engineering_data()
        bom_materials = self.bom_data if isinstance(self.bom_data, list) else []
        fiber_results = self.fiber_data.get('fiber_table', []) if isinstance(self.fiber_data, dict) else []

        # 为每个设备生成指令
        for boite in eng.get('objects', {}).get('boite', []):
            obj_type = boite.get('type', '')
            if obj_type in PCP_KNOWLEDGE:
                location = f"X={boite.get('x', '')}, Y={boite.get('y', '')}"
                environment = detect_environment(boite)
                inst = ConstructionInstruction(
                    object_type=obj_type,
                    object_code=boite['code'],
                    location=location,
                    environment=environment,
                    bom_materials=bom_materials,
                    fiber_results=fiber_results
                )
                self.instructions.append(inst.generate())

        # 为光缆生成指令
        for cable in eng.get('objects', {}).get('cable', []):
            loc = f"{cable.get('origine', '')} → {cable.get('extremite', '')}"
            environment = detect_environment(cable)
            inst = ConstructionInstruction(
                object_type='CABLE',
                object_code=cable['code'],
                location=loc,
                environment=environment,
                bom_materials=bom_materials,
                fiber_results=fiber_results
            )
            self.instructions.append(inst.generate())

        return self.instructions

    def export(self, output_dir: str = None):
        result = self.generate_all()
        if output_dir:
            export_construction_to_csv(result, os.path.join(output_dir, 'construction_output.csv'))
            export_construction_to_json(result, os.path.join(output_dir, 'construction_output.json'))
        else:
            export_construction_to_csv(result)
            export_construction_to_json(result)
        return result


if __name__ == '__main__':
    agent = ConstructionAgent()
    instructions = agent.generate_all()
    print(f'[施工指令Agent] 共生成 {len(instructions)} 条施工指令')
    for inst in instructions:
        obj = inst['施工对象']
        env = obj.get('施工环境', '未知')
        print(f'  {obj["对象类型"][:40]:40s} | {obj["对象编码"]:25s} | 环境:{env}')
    agent.export()
