# Construction Instruction Agent

施工指令生成 Agent，用于通信工程 FTTH 网络。根据工程对象（PBO/BPE/光缆）的类型和施工环境，自动检索 PCP 规程知识库，生成结构化的施工指令。

## 功能

- 根据施工对象类型自动匹配 PCP 规程
- 支持三种类型：PBO（杆装分线盒）、BPE（楼宇接入点）、光缆敷设
- 自动检测施工环境（架空/地下/管道/室内）
- 根据环境附加额外安全、工艺和工具要求
- 生成结构化施工指令：前置条件、施工步骤、工艺要求、安全要求、测试要求、验收标准
- 自动关联 BOM 物料清单到施工指令
- 导出 CSV + JSON 格式

## 文件结构

```
Construction_Agent_Repo/
├── construction_agent.py         # 施工指令Agent 核心代码
├── export_templates.py           # 导出模板工具（CSV + JSON）
├── mock_data/
│   └── engineering_objects.json  # 工程对象 Mock 数据
├── .gitignore
├── requirements.txt
└── README.md
```

## 快速开始

### 环境要求

- Python 3.8+
- 无需第三方依赖

### 运行

```bash
python construction_agent.py
```

### 代码调用

```python
from construction_agent import ConstructionAgent

agent = ConstructionAgent()
instructions = agent.generate_all()
for inst in instructions:
    obj = inst['施工对象']
    print(f"{obj['对象类型']:40s} | {obj['对象编码']} | 环境:{obj['施工环境']}")

agent.export()
```

### 输出示例

```
Building Entrance Point (BPE) | BPE-JAD-MAR-1021 | 环境:地下 | 7步 | 3项测试
Pole Mounted Distribution Box | PBO-JAD-MAR-0001 | 环境:架空 | 7步 | 3项测试
光缆敷设(架空/管道)            | CDI-UNF-EJA01    | 环境:架空 | 5步 | 2项测试
```

## 核心逻辑

### 施工环境自动检测

| 安装方式(mode_pose) | 检测环境 | 附加要求 |
|---------------------|----------|----------|
| AERIEN / POLE | 架空 | 高空作业许可、防坠落、天气监测 |
| CHAMBRE / SOUTERRAIN | 地下 | 通风设备、气体检测、防爆照明 |
| CONDUIT / FAÇADE | 管道 | 管道通风、防坠落、穿管器 |
| INTERIEUR / MUR | 室内 | 防火措施、粉尘防护、防火泥 |

### PCP 规程知识库

| 类型 | 施工对象 | 步骤 | 测试项 | 规程章节 |
|------|----------|------|--------|----------|
| PBO | 杆装分线盒 | 7步 | 3项 | Section 3.2 |
| BPE | 楼宇接入点 | 7步 | 3项 | Section 3.3 |
| CABLE | 光缆敷设 | 5步 | 2项 | Section 4.1 |

### 施工指令结构

每条施工指令包含：
- **施工对象**：类型、编码、位置、施工环境
- **所需材料**：从BOM结果中筛选关联物料
- **前置条件**：安全交底、环境准备、物料核对
- **施工步骤**：按顺序的操作步骤（含详细说明）
- **工艺要求**：基础要求 + 环境附加要求
- **安全要求**：基础要求 + 环境附加要求
- **测试要求**：OTDR、光功率、接地电阻等
- **质量检查点**：材料验收、过程旁站、隐蔽工程、完工测试
- **验收标准**：测试通过、标签完整、记录可追溯
- **规程引用**：规程名称、章节、版本号
- **环境附加要求**：额外工具清单

### 数据流

```
BOM Agent (物料清单) ───┐
                         ├──→ Construction Agent → 施工指令 (CSV+JSON)
纤芯分配Agent (分配表) ──┘         ↑
                         工程对象数据(陈友成)
```

## 自定义数据

### 添加新的施工类型

在 `PCP_KNOWLEDGE` 字典中添加新条目即可。

### 添加新的环境类型

在 `ENV_REQUIREMENTS` 字典中添加新的环境要求映射。

## 对接生产环境

当前为原型阶段，使用内嵌 PCP 知识库。待龙玉民提供结构化的 PCP 知识库后，替换为外部加载。

## License

Internal Use Only