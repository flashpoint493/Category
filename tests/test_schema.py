"""
Schema 模块测试
"""

import pytest
from pathlib import Path

from catskill.schema import (
    SchemaLoader,
    load_config,
    ConfigSchema,
    DomainSchema,
    TypeSchema,
    SkillSchema,
    SkillTypeSchema,
    SkillSourceSchema,
)
from returns.result import Success, Failure


class TestSchemaModels:
    """Schema 模型测试"""
    
    def test_type_schema_creation(self):
        """测试类型 Schema 创建"""
        type_schema = TypeSchema(
            name="Location",
            description="地理位置",
            attributes={"city": "string"}
        )
        assert type_schema.name == "Location"
        assert type_schema.attributes == {"city": "string"}
    
    def test_type_schema_name_validation(self):
        """测试类型名称必须大写开头"""
        with pytest.raises(ValueError, match="大写字母"):
            TypeSchema(name="location")
    
    def test_skill_schema_creation(self):
        """测试技能 Schema 创建"""
        skill_schema = SkillSchema(
            name="get_weather",
            input="Location",
            output="Weather",
            description="获取天气",
            types=[SkillTypeSchema.QUERY],
            source=SkillSourceSchema.MCP,
        )
        assert skill_schema.name == "get_weather"
        assert skill_schema.input == "Location"
        assert skill_schema.output == "Weather"
    
    def test_domain_schema_creation(self):
        """测试领域 Schema 创建"""
        domain = DomainSchema(
            name="weather",
            version="1.0",
            types=[
                TypeSchema(name="Location"),
                TypeSchema(name="Weather"),
            ],
            skills=[
                SkillSchema(name="get_weather", input="Location", output="Weather"),
            ],
        )
        assert domain.name == "weather"
        assert len(domain.types) == 2
        assert len(domain.skills) == 1
    
    def test_config_schema_creation(self):
        """测试配置 Schema 创建"""
        config = ConfigSchema(
            domains=[
                DomainSchema(name="test", version="1.0")
            ]
        )
        assert len(config.domains) == 1


class TestSchemaLoader:
    """Schema 加载器测试"""
    
    def test_load_yaml_string(self):
        """测试从 YAML 字符串加载"""
        yaml_content = """
domains:
  - name: test
    version: "1.0"
    types:
      - name: TypeA
      - name: TypeB
    skills:
      - name: skill1
        input: TypeA
        output: TypeB
"""
        loader = SchemaLoader()
        result = loader.load_string(yaml_content, format="yaml")
        
        assert isinstance(result, Success)
        config = result.unwrap()
        assert len(config.domains) == 1
        assert config.domains[0].name == "test"
    
    def test_build_registry(self):
        """测试从配置构建注册表"""
        yaml_content = """
domains:
  - name: test
    version: "1.0"
    types:
      - name: TypeA
        description: "类型 A"
      - name: TypeB
        description: "类型 B"
    skills:
      - name: transform
        input: TypeA
        output: TypeB
        types: [transform]
"""
        loader = SchemaLoader()
        config_result = loader.load_string(yaml_content)
        assert isinstance(config_result, Success)
        
        registry_result = loader.build_registry(config_result.unwrap())
        assert isinstance(registry_result, Success)
        
        registry = registry_result.unwrap()
        assert len(registry) == 1
        assert len(registry.types) == 2
    
    def test_load_invalid_yaml(self):
        """测试加载无效 YAML"""
        loader = SchemaLoader()
        result = loader.load_string("invalid: [yaml: content", format="yaml")
        assert isinstance(result, Failure)
    
    def test_load_missing_required_field(self):
        """测试缺少必填字段"""
        yaml_content = """
domains:
  - version: "1.0"
"""
        loader = SchemaLoader()
        result = loader.load_string(yaml_content)
        assert isinstance(result, Failure)


class TestLoadConfig:
    """便捷函数测试"""
    
    def test_load_example_file(self):
        """测试加载示例文件"""
        example_path = Path(__file__).parent.parent / "examples" / "weather.yaml"
        
        if example_path.exists():
            result = load_config(example_path)
            assert isinstance(result, Success)
            
            registry = result.unwrap()
            assert len(registry) >= 1
    
    def test_load_nonexistent_file(self):
        """测试加载不存在的文件"""
        result = load_config("/nonexistent/path/config.yaml")
        assert isinstance(result, Failure)
