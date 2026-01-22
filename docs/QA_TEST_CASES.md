# CatSkill 测试用例手册

## 测试用例格式

```
### TC-{模块}-{序号}: {测试名称}
- **关联**: TASK-XXX
- **前置**: {前置条件}
- **步骤**:
  1. {步骤1}
  2. {步骤2}
- **预期**: {预期结果}
- **状态**: 🟢/🟡/🔴/⚪
```

---

## M1 核心引擎测试用例

### TC-CORE-001: Object 创建与比较
- **关联**: M1-核心引擎
- **前置**: catskill 已安装
- **步骤**:
  1. `from catskill.core import Object`
  2. 创建两个同名 Object
  3. 比较相等性
- **预期**: 同名对象相等，可用于 set/dict
- **状态**: 🟢 PASS

### TC-CORE-002: Morphism 组合
- **关联**: M1-核心引擎
- **前置**: catskill 已安装
- **步骤**:
  1. 创建 A→B 和 B→C 两个态射
  2. 调用 `f.compose(g)`
- **预期**: 返回 Success[Morphism]，结果为 A→C
- **状态**: 🟢 PASS

### TC-CORE-003: Morphism 类型不匹配组合
- **关联**: M1-核心引擎
- **前置**: catskill 已安装
- **步骤**:
  1. 创建 A→B 和 C→D 两个态射（类型不匹配）
  2. 调用 `f.compose(g)`
- **预期**: 返回 Failure，包含错误信息
- **状态**: 🟢 PASS

### TC-SKILL-001: Skill 创建与转态射
- **关联**: M1-核心引擎
- **前置**: catskill 已安装
- **步骤**:
  1. 创建 Skill(input_type=A, output_type=B)
  2. 调用 `skill.to_morphism()`
- **预期**: 返回 Morphism(source=A, target=B)
- **状态**: 🟢 PASS

### TC-SKILL-002: SkillChain 创建
- **关联**: M1-核心引擎
- **前置**: catskill 已安装
- **步骤**:
  1. 创建 skill1(A→B), skill2(B→C)
  2. 调用 `SkillChain.create(skill1, skill2)`
- **预期**: 返回 Success[SkillChain]
- **状态**: 🟢 PASS

### TC-ENGINE-001: SkillRegistry 注册技能
- **关联**: M1-核心引擎
- **前置**: catskill 已安装
- **步骤**:
  1. 创建 SkillRegistry
  2. 调用 `registry.register_skill(skill)`
- **预期**: 返回 Success，技能和类型都被注册
- **状态**: 🟢 PASS

### TC-ENGINE-002: PathFinder 可达性检查
- **关联**: M1-核心引擎
- **前置**: SkillRegistry 已注册技能
- **步骤**:
  1. 创建 PathFinder(registry)
  2. 调用 `finder.can_reach(source, target)`
- **预期**: 返回 True/False
- **状态**: 🟢 PASS

### TC-ENGINE-003: PathFinder 最短路径
- **关联**: M1-核心引擎
- **前置**: SkillRegistry 已注册技能
- **步骤**:
  1. 创建 PathFinder(registry)
  2. 调用 `finder.find_shortest_path(source, target)`
- **预期**: 返回 Success[SkillChain]
- **状态**: 🟢 PASS

### TC-ENGINE-004: PathFinder 反向查询
- **关联**: M1-核心引擎
- **前置**: SkillRegistry 已注册技能
- **步骤**:
  1. 创建 PathFinder(registry)
  2. 调用 `finder.get_required_inputs(target)`
- **预期**: 返回能到达 target 的所有类型列表
- **状态**: 🟢 PASS

### TC-CLI-001: catskill version
- **关联**: M1-CLI
- **前置**: catskill 已安装
- **步骤**:
  1. 运行 `catskill version`
- **预期**: 输出 "CatSkill v0.1.0"
- **状态**: 🟢 PASS

### TC-CLI-002: catskill --help
- **关联**: M1-CLI
- **前置**: catskill 已安装
- **步骤**:
  1. 运行 `catskill --help`
- **预期**: 显示帮助信息，包含所有子命令
- **状态**: 🟢 PASS

### TC-CLI-003: catskill validate
- **关联**: M1-CLI
- **前置**: catskill 已安装，examples/weather.yaml 存在
- **步骤**:
  1. 运行 `catskill validate examples/weather.yaml`
- **预期**: 输出 "OK 配置文件格式正确"，显示域、类型、技能数量
- **状态**: 🟢 PASS

### TC-CLI-004: catskill find-path
- **关联**: M1-CLI
- **前置**: catskill 已安装，examples/weather.yaml 存在
- **步骤**:
  1. 运行 `catskill find-path Location Weather -c examples/weather.yaml`
- **预期**: 显示最短路径表格
- **状态**: 🟢 PASS

### TC-CLI-005: catskill find-path --all
- **关联**: M1-CLI
- **前置**: catskill 已安装，examples/weather.yaml 存在
- **步骤**:
  1. 运行 `catskill find-path Location Weather -c examples/weather.yaml --all`
- **预期**: 显示所有路径列表
- **状态**: 🟢 PASS

### TC-CLI-006: catskill graph
- **关联**: M1-CLI
- **前置**: catskill 已安装，examples/weather.yaml 存在
- **步骤**:
  1. 运行 `catskill graph -c examples/weather.yaml`
- **预期**: 显示技能图表格
- **状态**: 🟢 PASS

---

## M1 Schema 测试用例

### TC-SCHEMA-001: TypeSchema 创建
- **关联**: M1-Schema
- **前置**: catskill 已安装
- **步骤**:
  1. 创建 TypeSchema(name="Location")
- **预期**: 成功创建，name 属性正确
- **状态**: 🟢 PASS

### TC-SCHEMA-002: TypeSchema 名称验证
- **关联**: M1-Schema
- **前置**: catskill 已安装
- **步骤**:
  1. 创建 TypeSchema(name="location")（小写）
- **预期**: 抛出 ValueError，提示必须大写开头
- **状态**: 🟢 PASS

### TC-SCHEMA-003: 加载 YAML 配置
- **关联**: M1-Schema
- **前置**: catskill 已安装
- **步骤**:
  1. 调用 loader.load_string(yaml_content)
- **预期**: 返回 Success[ConfigSchema]
- **状态**: 🟢 PASS

### TC-SCHEMA-004: 构建 Registry
- **关联**: M1-Schema
- **前置**: catskill 已安装
- **步骤**:
  1. 加载配置
  2. 调用 loader.build_registry(config)
- **预期**: 返回 Success[SkillRegistry]，包含正确的技能和类型
- **状态**: 🟢 PASS

### TC-SCHEMA-005: 加载示例文件
- **关联**: M1-Schema
- **前置**: examples/weather.yaml 存在
- **步骤**:
  1. 调用 load_config("examples/weather.yaml")
- **预期**: 返回 Success[SkillRegistry]
- **状态**: 🟢 PASS

---

## 测试统计

| 模块 | 通过 | 部分 | 失败 | 跳过 | 总计 |
|-----|-----|-----|-----|-----|-----|
| CORE | 4 | 0 | 0 | 0 | 4 |
| SKILL | 2 | 0 | 0 | 0 | 2 |
| ENGINE | 4 | 0 | 0 | 0 | 4 |
| CLI | 6 | 0 | 0 | 0 | 6 |
| SCHEMA | 5 | 0 | 0 | 0 | 5 |
| **总计** | **21** | **0** | **0** | **0** | **21** |

---
*最后更新: 2026-01-22*
